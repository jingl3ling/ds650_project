import { createElement as h, useEffect, useMemo, useRef } from 'react';
import { axisLeft, brushY, extent, line, scaleLinear, scalePoint, select } from 'd3';

const AXES = [
  { key: 'Hours_Studied', label: 'Hours Studied' },
  { key: 'Attendance', label: 'Attendance (%)' },
  { key: 'Sleep_Hours', label: 'Sleep Hours' },
  { key: 'Previous_Scores', label: 'Previous Scores' },
  { key: 'Exam_Score', label: 'Exam Score' },
];
const WIDTH = 900;
const HEIGHT = 320;
const TOP = 46;
const BOTTOM = 300;
const EMPTY_ROWS = [];
const EMPTY_RANGES = {};

function matchesRanges(row, ranges) {
  return Object.entries(ranges).every(([key, [low, high]]) => (
    row[key] >= low && row[key] <= high
  ));
}

function drawChart(node, rows, publishRanges) {
  const svg = select(node);
  const x = scalePoint().domain(AXES.map(({ key }) => key)).range([78, WIDTH - 78]);
  const y = {};
  for (const { key } of AXES) {
    const [low, high] = extent(rows, (row) => row[key]);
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
  }

  for (const { key, label } of AXES) {
    const axis = svg.append('g')
      .attr('class', 'parallel-axis')
      .attr('data-dimension', key)
      .attr('transform', `translate(${x(key)},0)`);
    axis.append('g').call(axisLeft(y[key]).ticks(5));
    axis.append('text').attr('class', 'parallel-axis-label')
      .attr('text-anchor', 'middle').attr('y', 22).text(label);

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

export function ParallelCoordinates({ id, rows = EMPTY_ROWS, ranges = EMPTY_RANGES, setProps }) {
  const svgRef = useRef(null);
  const applyRanges = useRef(null);
  const publishRanges = useRef(null);
  const completeRows = useMemo(() => rows.filter((row) => (
    AXES.every(({ key }) => Number.isFinite(row[key]))
  )), [rows]);

  useEffect(() => {
    publishRanges.current = (next) => setProps?.({ ranges: next });
  }, [setProps]);

  useEffect(() => {
    const node = svgRef.current;
    if (!node) return;
    applyRanges.current = drawChart(node, completeRows, (next) => publishRanges.current(next));
    return () => {
      select(node).selectAll('*').remove();
      applyRanges.current = null;
    };
  }, [completeRows]);

  useEffect(() => {
    applyRanges.current?.(ranges);
  }, [completeRows, ranges]);

  const hasBrush = Object.keys(ranges).length > 0;
  const count = hasBrush
    ? completeRows.filter((row) => matchesRanges(row, ranges)).length
    : completeRows.length;

  return h('section', { id, className: 'parallel-coordinates' },
    h('h2', null, 'Student Performance Explorer'),
    completeRows.length > 0
      ? h('div', null,
        h('p', null, 'Drag on one or more axes to select students. Hover over a line for its values.'),
        h('div', { className: 'parallel-controls' },
          h('button', {
            type: 'button',
            disabled: !hasBrush,
            onClick: () => setProps?.({ ranges: {} }),
          }, 'Clear Brushes'),
          h('span', { role: 'status' },
            `${count.toLocaleString('en-US')} of ${completeRows.length.toLocaleString('en-US')} charted students selected`),
        ),
        h('svg', {
          ref: svgRef,
          viewBox: `0 0 ${WIDTH} ${HEIGHT}`,
          role: 'img',
          'aria-label': 'Parallel coordinates chart with five student performance axes',
        }),
      )
      : h('p', { role: 'status' }, rows.length
        ? 'No complete student profiles to display.'
        : 'Upload a CSV or select a school type with student data.'),
    completeRows.length < rows.length
      && h('p', null, 'This chart uses students with values on all five axes.'),
  );
}
