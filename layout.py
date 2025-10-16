# layout.py
# This module defines the UI with a dynamic stepper and persistent state.

from dash import html, dcc
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from config import sections, required_fields, STEP_CONFIG_BASIC, STEP_CONFIG_ADVANCED

def _create_owner_layout():
    """Creates the layout for the 'Owner' field."""
    return dmc.Stack([
        dmc.Text("Owner (Name and Email)", fw=500),
        dmc.Text(sections["Owner (Name and Email)"], size="xs"),
        dmc.Checkbox(
            id="add-self-as-owner-checkbox",
            label="Add self as owner (Adds user name and email to owner list)",
            checked=False,
            mt=10,
        ),
        dmc.Stack(
            id="owner_container",
            children=[] 
        ),
        dmc.Button("Add Owner", id="add_owner_btn", size="xs", variant="outline", mt=5),
    ])

def _create_contacts_layout():
    """Creates the layout for the 'Additional Point of Contacts' field."""
    return dmc.Stack([
        dmc.Text("Additional Point of Contacts", fw=500),
        dmc.Text(sections["Additional Point of Contacts"], size="xs"),
        dmc.Stack(
            id="additional_contacts_container",
            children=[]
        ),
        dmc.Button("Add Contact", id="add_contact_btn", size="xs", variant="outline", mt=5),
    ])

def _create_faq_layout():
    """Creates the layout for the 'FAQ' field."""
    return dmc.Stack([
        dmc.Text("FAQ", fw=500),
        dmc.Text(sections["FAQ"], size="xs"),
        dmc.Stack(
            id="faq_container",
            children=[]
        ),
        dmc.Button("Add FAQ", id="add_faq_btn", size="xs", variant="outline", mt=5),
    ])

def _create_visuals_layout():
    """Creates the layout for the 'Visuals' field."""
    return dmc.Stack([
        dmc.Text("Visuals", fw=500),
        dmc.Text("Enter a public URL (recommended) or a local file path (requires manual file copying).", size="xs"),
        dmc.Stack(
            id="visuals_container",
            children=[]
        ),
        dmc.Button("Add Another Visual", id="add_visual_btn", size="xs", variant="outline", mt=5)
    ])

COMPLEX_FIELD_GENERATORS = {
    "Owner (Name and Email)": _create_owner_layout,
    "Additional Point of Contacts": _create_contacts_layout,
    "FAQ": _create_faq_layout,
    "Visuals": _create_visuals_layout,
}

def create_complex_field_layout(section_name):
    """Creates layout for special, non-textarea optional fields using a dispatch dictionary."""
    generator_func = COMPLEX_FIELD_GENERATORS.get(section_name)
    if generator_func:
        return generator_func()
    return None


def create_input_field(section_name, is_required):
    """Creates a styled text area input field."""
    return dmc.Stack(
        gap="xs",
        children=[
            dmc.Text(section_name, fw=500, size="sm"),
            dmc.Text(sections[section_name], size="xs"),
            dmc.Textarea(
                id={'type': 'readme-input', 'section': section_name},
                required=is_required,
                autosize=True,
                minRows=2,
            ),
        ]
    )

def _create_all_step_contents():
    """
    Creates the content for ALL steps at once, grouping optional fields into accordions.
    """
    all_contents = []
    # CHANGED: Iterate over the advanced config as it's a superset of all possible steps
    for step_name, config in STEP_CONFIG_ADVANCED.items():
        step_fields = config["fields"]
        
        required_layouts = []
        optional_layouts = []

        # Separate fields into required and optional layouts
        for field in step_fields:
            is_complex = field in COMPLEX_FIELD_GENERATORS # Check against the keys of complex fields 
            
            if field in required_fields:
                layout = create_complex_field_layout(field) if is_complex else create_input_field(field, True)
                paper = dmc.Paper(
                    layout, 
                    shadow="xs", 
                    p="md", 
                    withBorder=True,
                    c="white",
                    style={
                        "backgroundColor": "light-dark(var(--mantine-color-required-blue-10), var(--mantine-color-required-blue-10))"
                    }
                )
                required_layouts.append(paper)
            else:
                layout = create_complex_field_layout(field) if is_complex else create_input_field(field, False)
                optional_layouts.append(layout)
        
        final_step_layout = []
        if required_layouts:
            final_step_layout.extend(required_layouts)
            
        if optional_layouts:
            accordion = dmc.Accordion(
                variant="contained",
                chevronPosition="right",
                style={
                    "backgroundColor": "light-dark(white, var(--mantine-color-dark-6))",
                    "borderRadius": "var(--mantine-radius-md)",
                },
                children=[
                    dmc.AccordionItem(
                        [
                            dmc.AccordionControl("Optional Fields"),
                            dmc.AccordionPanel(dmc.Stack(gap="md", children=optional_layouts)),
                        ],
                        value="optional-fields"
                    )
                ]
            )
            final_step_layout.append(accordion)

        content_wrapper = html.Div(
            id={'type': 'step-content-wrapper', 'step_name': step_name},
            children=dmc.Stack(gap="lg", children=final_step_layout),
            style={'display': 'none'}
        )
        all_contents.append(content_wrapper)
        
    return all_contents

def create_layout():
    """Generates the main application layout container."""
    main_content = dmc.Container([
        dcc.Download(id="download-readme"),
        html.Button("Generate README", id="generate_btn", style={'display': 'none'}),
        dmc.Modal(id="success-modal", title=dmc.Text("Success!", fw=700), centered=True, zIndex=10000, children=[ dmc.Stack([ dmc.Text("Your README.md file has been generated and the download has started."), dmc.Button("Start Over", id="modal-start-over-button", fullWidth=True, mt="md")])]),
        
        dmc.Group(justify="space-between", align="center", mb=20, children=[
            dmc.Title(
                dmc.Group(
                    [
                        DashIconify(
                            icon="ic:baseline-apple",
                            color="light-dark(var(--mantine-color-required-blue-10), var(--mantine-color-required-blue-10))",
                            height=75,
                        ),
                        html.Span(
                            "README Generator",
                            style={
                                # Nudging the text down manually to better line up with center of icon
                                "paddingTop": "10px"
                            }
                        )
                    ],
                ),
                order=2,
                style={
                    "display": "flex",
                    "align-items": "center",
                    "gap": "var(--mantine-spacing-sm)",
                    "line-height": "1"
                }
            ),
            dmc.Switch(
                id="color-scheme-switch",
                size="lg",
                offLabel=DashIconify(icon="radix-icons:sun", width=20),
                onLabel=DashIconify(icon="radix-icons:moon", width=20)
            )
        ]),
        html.Div(id="welcome-message", style={"textAlign": "center",}),
        dmc.Center(
            dmc.Alert(
                title="Choose Your README Build",
                icon=DashIconify(icon="radix-icons:info-circled"),
                color="var(--mantine-color-required-blue-10)",
                variant="outline",
                mt="md",
                mb=20,
                mx=10,
                style={
                        "backgroundColor": "light-dark(var(--mantine-color-alert-background-0), var(--mantine-color-alert-background-0)",
                        "width": "66.67%",
                        "marginLeft": "auto",
                        "marginRight": "auto",
                },
                children=[
                    dmc.List(
                        size="md",
                        children=[
                            dmc.ListItem(
                                [
                                    # Using a list of components inside the ListItem for mixed styling
                                    dmc.Text("Basic:", span=True, fw=700),
                                    " optimized for speed, providing just the essential information a user needs to get up and running immediately."
                                ]
                            ),
                            dmc.ListItem(
                                [
                                    dmc.Text("Advanced:", span=True, fw=700),
                                    " builds a complete technical manual, detailing the project's role within the larger ecosystem, which is vital for enabling deep collaboration and ensuring long-term support."
                                ]
                            ),
                        ],
                    ),
                    dmc.Space(h=10),
                    dmc.Center(
                        children=[
                            dmc.Group(
                                align="center",
                                gap="xs",
                                children=[
                                    DashIconify(icon="radix-icons:info-circled"),
                                    dmc.Text("Required Fields have a blue background", size="sm")
                                ]
                            )
                        ]
                    )   
                ]
            ),

        ),

        dmc.SegmentedControl(
            id="mode-selector",
            value="basic",
            data=[
                {"label": "Basic", "value": "basic"},
                {"label": "Advanced", "value": "advanced"},
                # {"label": "AI (Coming Soon)", "value": "ai", "disabled": True}, Will re-enable once AI is implemented
            ],
            fullWidth=True,
            mb=20,
            style={
                "border": "1px solid light-dark(var(--mantine-color-gray-3), var(--mantine-color-dark-4))",
                "borderRadius": "var(--mantine-radius-md)", # Use mantine's default radius
                "padding": "4px",
            }
        ),
        
        dmc.Stepper(
            id="dynamic-stepper", 
            color="light-dark(var(--mantine-color-required-blue-10), var(--mantine-color-required-blue-10))", 
            active=0, 
            allowNextStepsSelect=False, 
            styles={"steps": {"display": "none"}}
        ),

        dmc.Space(h=10),

        html.Div(id="stepper-content-container", children=_create_all_step_contents()),

        dmc.Group(id="stepper-controls", justify="center", mt="xl", children=[
            dmc.Button("Back", id="back-button", variant="default"),
            dmc.Button("Next", id="next-button"),
        ]),

    ], fluid=True, p="lg")

    return html.Div(
        id="app-container",
        children=[main_content]
    )

