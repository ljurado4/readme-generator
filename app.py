# app.py
# This is the main entry point for the Dash application.

from dash import Dash, dcc, clientside_callback, Input, Output
import dash_mantine_components as dmc
from layout import create_layout
from callbacks import register_callbacks

 # Exception used to allow for dynamic rendering in dash
app = Dash(__name__, suppress_callback_exceptions=True)
app.title = "README Generator"
app_server = app.server

app.layout = dmc.MantineProvider(
    withCssVariables=True,
    theme={
        "colorScheme": "light",
        
        "colors": {
            #Color that can be used for themeing can be set here 
            "required-blue": [
                "#e7f5ff",
                "#d0ebff",
                "#a5d8ff",
                "#74c0fc",
                "#4dabf7",
                "#339af0",
                "#228be6",
                "#1c7ed6",
                "#1971c2",
                "#1864ab",
                "#3170db", # Blue color most in line with Apple blue seen on internal pages
            ],
            "alert-background": [
                "#ffe4c445",
            ]
        },
    },
    children=[
        # Used for refresh of page after user generates README
        dcc.Location(id="app-url", refresh=True),
        dmc.NotificationContainer(id="notification-container", position="top-right", zIndex=1000),
        create_layout()
    ]
)

# Clientside callback for light/dark switching as per mantine guidance
clientside_callback(
    """
    (switchOn) => {
       const theme = switchOn ? 'dark' : 'light';
       document.documentElement.setAttribute('data-mantine-color-scheme', theme);
       localStorage.setItem('mantine-theme', theme);
       
       // Define the style for our container
       const style = {
           "backgroundColor": switchOn ? "#1A1B1E" : "#F1F1F1",
           "minHeight": "100vh",
           "padding": ".5rem 4rem",
       };

       // Return the style for the new output
       return [window.dash_clientside.no_update, style];
    }
    """,
    Output("color-scheme-switch", "id", allow_duplicate=True),
    Output("app-container", "style", allow_duplicate=True), 
    Input("color-scheme-switch", "checked"),
    prevent_initial_call=True,
)

clientside_callback(
    """
    () => {
        const currentTheme = document.documentElement.getAttribute('data-mantine-color-scheme') || 'light';
        const isDark = currentTheme === 'dark';
        
        const style = {
            "backgroundColor": isDark ? "#1A1B1E" : "#F8F8F8",
            "minHeight": "100vh"
        };

        // Return the switch state AND the container style
        return [isDark, style];
    }
    """,
    Output("color-scheme-switch", "checked"),
    Output("app-container", "style"),
    Input("app-url", "pathname"),
    prevent_initial_call=False,
)

# Server side callbacks located in callbacks.py
register_callbacks(app)

if __name__ == "__main__":
    app_server.run(debug=True)