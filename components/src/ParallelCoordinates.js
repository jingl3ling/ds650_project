import { createElement as h, useEffect, useMemo, useRef, useState } from 'react';
import { axisLeft, brushY, extent, line, median, scaleLinear, scalePoint, select } from 'd3';

const AXES = [
  { key: 'Hours_Studied', label: 'Hours Studied' },
  { key: 'Attendance', label: 'Attendance (%)' },
  { key: 'Sleep_Hours', label: 'Sleep Hours' },
  { key: 'Previous_Scores', label: 'Previous Scores' },
  { key: 'Exam_Score', label: 'Exam Score' },
];
const DEFAULT_WIDTH = 900;
const HEIGHT = 320;
const TOP = 46;
const BOTTOM = 300;
const EMPTY_ROWS = [];
const EMPTY_RANGES = {};
const rangeNumber = new Intl.NumberFormat('en-US', { maximumSignificantDigits: 4 });

function matchesRanges(row, ranges) {
  return Object.entries(ranges).every(([key, [low, high]]) => (
    row[key] >= low && row[key] <= high
  ));
}

function drawChart(node, rows, domains, width, publishRanges) {
  const svg = select(node);
  svg.style('--parallel-opacity', Math.min(0.62, 2.6 / Math.sqrt(rows.length)));
  svg.style('--parallel-muted-opacity', Math.min(0.10, 0.9 / Math.sqrt(rows.length)));
  const compact = width < 560;
  const inset = compact ? 32 : 74;
  const x = scalePoint().domain(AXES.map(({ key }) => key)).range([inset, width - inset]);
  const y = {};
  for (const { key } of AXES) {
    const [low, high] = domains[key] ?? extent(rows, (row) => row[key]);
    const domain = low === high ? [low - 0.5, high + 0.5] : [low, high];
    y[key] = scaleLinear().domain(domain).nice().range([BOTTOM, TOP]);
  }

  const path = line();
  const paths = svg.append('g').attr('class', 'parallel-lines')
    .selectAll('path')
    .data(rows)
    .join('path')
    .attr('class', 'parallel-line')
    .attr('d', (row) => path(AXES.map(({ key }) => [x(key), y[key](row[key])])));
  paths.append('title').text((row) => AXES.map(({ key, label }) => (
    `${label}: ${row[key]}`
  )).join('\n'));

  const brushes = [];
  let activeRanges = {};

  function highlight() {
    const hasBrush = Object.keys(activeRanges).length > 0;
    paths.attr('class', (row) => {
      if (!hasBrush) return 'parallel-line';
      return matchesRanges(row, activeRanges)
        ? 'parallel-line is-selected'
        : 'parallel-line is-muted';
    });
    if (hasBrush) {
      const selected = paths.filter('.is-selected');
      svg.style('--parallel-selected-opacity', Math.min(0.85, 5 / Math.sqrt(selected.size() || 1)));
      selected.raise();
    } else {
      paths.order();
    }
    svg.selectAll('.parallel-axis').classed('is-active', function setActiveAxis() {
      return Object.hasOwn(activeRanges, select(this).attr('data-dimension'));
    });
  }

  for (const { key, label } of AXES) {
    const axis = svg.append('g')
      .attr('class', 'parallel-axis')
      .attr('data-dimension', key)
      .attr('transform', `translate(${x(key)},0)`);
    const tickFormat = key === 'Attendance' ? (value) => `${value}%` : null;
    axis.append('g').call(axisLeft(y[key]).ticks(5).tickFormat(tickFormat));
    const heading = axis.append('text')
      .attr('class', width < 360 ? 'parallel-axis-label is-compact' : 'parallel-axis-label')
      .attr('text-anchor', 'middle')
      .attr('y', compact ? 15 : 22);
    if (compact) {
      label.split(' ').forEach((word, index) => {
        heading.append('tspan').attr('x', 0).attr('dy', index ? '1.1em' : 0).text(word);
      });
    } else {
      heading.text(label);
    }

    const brush = brushY()
      .extent([[-12, TOP], [12, BOTTOM]])
      .on('end', (event) => {
        if (!event.sourceEvent) return;
        const next = { ...activeRanges };
        if (event.selection) {
          const [top, bottom] = event.selection;
          next[key] = [y[key].invert(bottom), y[key].invert(top)];
        } else {
          delete next[key];
        }
        activeRanges = next;
        highlight();
        publishRanges(next);
      });
    const group = axis.append('g').attr('class', 'parallel-brush').call(brush);
    brushes.push({ key, brush, group });
  }

  return (ranges) => {
    activeRanges = ranges;
    for (const { key, brush, group } of brushes) {
      const range = ranges[key];
      group.call(brush.move, range ? [y[key](range[1]), y[key](range[0])] : null);
    }
    highlight();
  };
}

export function ParallelCoordinates({
  id, rows = EMPTY_ROWS, ranges = EMPTY_RANGES, domains = EMPTY_RANGES, setProps,
}) {
  const svgRef = useRef(null);
  const applyRanges = useRef(null);
  const publishRanges = useRef(null);
  const [width, setWidth] = useState(DEFAULT_WIDTH);
  const completeRows = useMemo(() => rows.filter((row) => (
    AXES.every(({ key }) => Number.isFinite(row[key]))
  )), [rows]);
  const hasRows = completeRows.length > 0;

  useEffect(() => {
    publishRanges.current = (next) => setProps?.({ ranges: next });
  }, [setProps]);

  useEffect(() => {
    const node = svgRef.current;
    if (!node) return;
    const observer = new globalThis.ResizeObserver(([entry]) => {
      if (entry.contentRect.width > 0) {
        setWidth(Math.max(270, Math.round(entry.contentRect.width)));
      }
    });
    observer.observe(node);
    return () => observer.disconnect();
  }, [hasRows]);

  useEffect(() => {
    const node = svgRef.current;
    if (!node) return;
    applyRanges.current = drawChart(node, completeRows, domains, width, (next) => publishRanges.current(next));
    return () => {
      select(node).selectAll('*').remove();
      applyRanges.current = null;
    };
  }, [completeRows, domains, width]);

  useEffect(() => {
    applyRanges.current?.(ranges);
  }, [completeRows, domains, ranges, width]);

  const hasBrush = Object.keys(ranges).length > 0;
  const selectedRows = useMemo(() => (
    hasBrush ? completeRows.filter((row) => matchesRanges(row, ranges)) : completeRows
  ), [completeRows, hasBrush, ranges]);
  const insight = useMemo(() => {
    if (selectedRows.length < 2) return 'Five measures describe each complete student profile.';
    const attendance = rangeNumber.format(median(selectedRows, (row) => row.Attendance));
    const hours = rangeNumber.format(median(selectedRows, (row) => row.Hours_Studied));
    const scope = hasBrush ? 'highlighted' : 'charted';
    return `Across ${scope} profiles, median attendance is ${attendance}% and median study time is ${hours} hours.`;
  }, [selectedRows, hasBrush]);
  const activeAxisRanges = AXES
    .filter(({ key }) => Object.hasOwn(ranges, key))
    .map(({ key, label }) => {
      const [low, high] = ranges[key];
      const unit = key === 'Attendance' ? '%' : '';
      return h('span', { key, title: `${label}: ${low}${unit} to ${high}${unit}, inclusive` },
        `${label} ${rangeNumber.format(low)}${unit}–${rangeNumber.format(high)}${unit}`);
    });

  return h('section', { id, className: 'parallel-coordinates', 'aria-labelledby': `${id}-heading` },
    h('div', { className: 'chart-card-header' },
      h('div', { className: 'chart-card-intro' },
        h('h2', { id: `${id}-heading` }, 'Explore How Student Habits and Academic Performance Vary Together'),
        h('p', { className: 'chart-insight' }, insight),
        h('details', { className: 'chart-help' },
          h('summary', null, 'How to read'),
          h('p', null, 'Each line traces one student across five axes. Hover over a line for its values. '
            + 'Highlighted lines have all five values and match every brushed range, including both endpoints. '
            + 'They feed the other charts and summary while brushing. Dimmed lines show the other charted students.'),
        ),
      ),
    ),
    hasRows
      ? h('div', null,
        h('p', { id: `${id}-instructions`, className: 'chart-instruction' },
          'Drag along one or more axes to filter the other charts.'),
        h('div', { className: 'parallel-controls' },
          h('button', {
            type: 'button',
            disabled: !hasBrush,
            onClick: () => setProps?.({ ranges: {} }),
          }, 'Clear Brushes'),
          h('span', { role: 'status' },
            `${selectedRows.length.toLocaleString('en-US')} of ${completeRows.length.toLocaleString('en-US')} charted students selected`),
          hasBrush && h('span', { className: 'parallel-active-axes' },
            'Brushed ranges (approx.): ',
            activeAxisRanges.map((range, index) => index ? [' · ', range] : range)),
        ),
        h('svg', {
          ref: svgRef,
          viewBox: `0 0 ${width} ${HEIGHT}`,
          role: 'img',
          'aria-label': 'Parallel coordinates chart with five student performance axes',
          'aria-describedby': `${id}-instructions`,
        }),
      )
      : h('p', { role: 'status', className: 'chart-instruction' }, rows.length
        ? 'No complete student profiles match the current filters.'
        : 'No students match the current filters.'),
    completeRows.length < rows.length
      && h('p', { className: 'parallel-omissions' }, `${(rows.length - completeRows.length).toLocaleString('en-US')} students `
        + 'in the current filters are omitted here because they lack one or more axis values.'),
  );
}
