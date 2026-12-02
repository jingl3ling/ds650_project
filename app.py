from dash import Dash

from callbacks import register_callbacks
from layout import create_layout

app = Dash(__name__, title="Student Performance Dashboard")
server = app.server
app.layout = create_layout
register_callbacks(app)

if __name__ == "__main__":
    app.run()
