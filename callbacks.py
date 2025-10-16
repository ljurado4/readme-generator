# callbacks.py
# This module contains all the Dash callback functions for the application,

from dash import Input, Output, State, ctx, dcc, ALL, no_update
from dash.exceptions import PreventUpdate
import dash_mantine_components as dmc
from dash_iconify import DashIconify
# from flask import request  # REMOVE flask import
import tempfile
from pathlib import Path
from config import required_fields, STEP_CONFIG_BASIC, STEP_CONFIG_ADVANCED, sections
from generator import ReadmeGenerator


def register_callbacks(app):
    """Registers all callbacks for the Dash app."""

    @app.callback(
        Output("dynamic-stepper", "children"),
        Output("dynamic-stepper", "styles"),
        Output("dynamic-stepper", "size"),
        Input("mode-selector", "value")
    )
    def update_stepper_view(mode):
        # if mode == 'ai':
        #     return [dmc.StepperStep(label="AI Prompt", children=dmc.Text("AI mode coming soon!"))], {"steps": {"display": "flex"}}, "md"

        config_to_use = STEP_CONFIG_ADVANCED if mode == 'advanced' else STEP_CONFIG_BASIC
        steps_to_render = list(config_to_use.items())

        stepper_children = [
            dmc.StepperStep(label=name, description=config["description"])
            for name, config in steps_to_render
        ]
        stepper_children.append(
            dmc.StepperCompleted(
                children=dmc.Text(
                    "All steps completed! Click Generate to create your README.",
                    ta="center")))

        stepper_size = 'xs' if mode == 'advanced' else 'md'

        return stepper_children, {"steps": {"display": "flex"}}, stepper_size

    @app.callback(
        Output({'type': 'step-content-wrapper', 'step_name': ALL}, 'style'),
        Input("dynamic-stepper", "active"),
        State("mode-selector", "value"),
        State({'type': 'step-content-wrapper', 'step_name': ALL}, 'id')
    )
    def update_step_content_visibility(active_step_index, mode, all_wrapper_ids):
        # if mode == 'ai':
        #     return [{'display': 'none'}] * len(all_wrapper_ids)

        # Select the correct configuration based on the mode
        config_to_use = STEP_CONFIG_ADVANCED if mode == 'advanced' else STEP_CONFIG_BASIC
        steps_in_mode = list(config_to_use.keys())

        active_step_name = None
        if active_step_index < len(steps_in_mode):
            active_step_name = steps_in_mode[active_step_index]

        styles = [{
            'display': 'block'
        } if wrapper_id['step_name'] == active_step_name else {
            'display': 'none'
        } for wrapper_id in all_wrapper_ids]
        return styles

    @app.callback(
        Output("dynamic-stepper", "active"),
        Output("generate_btn", "n_clicks", allow_duplicate=True),
        Output("notification-container", "sendNotifications",
               allow_duplicate=True),
        Input("back-button", "n_clicks"),
        Input("next-button", "n_clicks"),
        Input("mode-selector", "value"),
        State("dynamic-stepper", "active"),
        State({'type': 'readme-input', 'section': ALL}, 'value'),
        State({'type': 'readme-input', 'section': ALL}, 'id'),
        State({"type": "owner_name", "index": ALL}, "value"),
        State({"type": "owner_email", "index": ALL}, "value"),
        prevent_initial_call=True
    )
    def update_stepper_navigation(back_clicks, next_clicks, mode,
                                   active_step, input_values, input_ids,
                                   owner_names, owner_emails):
        triggered_id = ctx.triggered_id

        if triggered_id == "mode-selector":
            return 0, no_update, no_update

        config_to_use = STEP_CONFIG_ADVANCED if mode == 'advanced' else STEP_CONFIG_BASIC
        steps_in_mode = list(config_to_use.keys())
        total_steps = len(steps_in_mode)

        if triggered_id == "back-button":
            return max(0, active_step - 1), no_update, no_update

        if triggered_id == "next-button":
            if active_step < total_steps:
                current_step_name = steps_in_mode[active_step]
                fields_on_this_step = config_to_use[current_step_name]["fields"]

                required_on_this_step = [
                    f for f in fields_on_this_step if f in required_fields
                ]
                form_data = {
                    item['section']: value
                    for item, value in zip(input_ids, input_values)
                }
                missing_fields = []
                for field in required_on_this_step:
                    if field == "Owner (Name and Email)":
                        if not any(
                                name and name.strip() for name in owner_names
                        ) or not any(
                                email and email.strip() for email in owner_emails):
                            missing_fields.append(field)
                    elif not form_data.get(field) or not form_data.get(
                            field).strip():
                        missing_fields.append(field)

                if missing_fields:
                    message = (
                        "Please fill out required fields on this step: " +
                        ", ".join(missing_fields))
                    notification_data = dict(
                        title="Missing Required Fields",
                        message=message,
                        color="red",
                        action="show",
                        icon=DashIconify(icon="radix-icons:cross-circled"),
                    )
                    return active_step, no_update, [notification_data]

            if active_step == total_steps:
                return active_step, (next_clicks or 0) + 1, no_update

            return min(total_steps, active_step + 1), no_update, no_update

        return active_step, no_update, no_update

    @app.callback(
        Output("next-button", "children"),
        Output("back-button", "style"),
        Input("dynamic-stepper", "active"),
        State("mode-selector", "value")
    )
    def update_button_text(active_step, mode):
        back_style = {
            'display': 'inline-block'
        } if active_step > 0 else {'display': 'none'}
        # if mode == 'ai':
        #     return "Generate", {'display': 'none'}

        # Select the correct configuration based on the step selected
        config_to_use = STEP_CONFIG_ADVANCED if mode == 'advanced' else STEP_CONFIG_BASIC
        steps_in_mode = list(config_to_use.keys())
        total_steps = len(steps_in_mode)

        if active_step == total_steps:
            return "Generate README", back_style
        return "Next", back_style

    @app.callback(
        Output("owner_container", "children"),
        Input("add_owner_btn", "n_clicks"),
        State("owner_container", "children"),
        prevent_initial_call=True
    )
    def add_owner_field(n_clicks, children):
        children.append(
            dmc.Group([
                dmc.TextInput(
                    id={'type': 'owner_name',
                        'index': n_clicks},
                    placeholder="Name",
                    style={"flex": 1}),
                dmc.TextInput(
                    id={'type': 'owner_email',
                        'index': n_clicks},
                    placeholder="Email",
                    style={"flex": 1})
            ]))
        return children

    @app.callback(
        Output("additional_contacts_container", "children"),
        Input("add_contact_btn", "n_clicks"),
        State("additional_contacts_container", "children"),
        prevent_initial_call=True
    )
    def add_contact_field(n_clicks, children):
        children.append(
            dmc.Group([
                dmc.TextInput(
                    id={'type': 'additional_contact_name',
                        'index': n_clicks},
                    placeholder="Name",
                    style={"flex": 1}),
                dmc.TextInput(
                    id={'type': 'additional_contact_email',
                        'index': n_clicks},
                    placeholder="Email",
                    style={"flex": 1})
            ]))
        return children

    @app.callback(
        Output("faq_container", "children"),
        Input("add_faq_btn", "n_clicks"),
        State("faq_container", "children"),
        prevent_initial_call=True
    )
    def add_faq_field(n_clicks, children):
        children.append(
            dmc.Group([
                dmc.Textarea(
                    id={'type': 'faq_question',
                        'index': n_clicks},
                    placeholder="Question",
                    style={"flex": 1}),
                dmc.Textarea(
                    id={'type': 'faq_answer',
                        'index': n_clicks},
                    placeholder="Answer",
                    style={"flex": 1})
            ]))
        return children

    @app.callback(
        Output("visuals_container", "children"),
        Input("add_visual_btn", "n_clicks"),
        State("visuals_container", "children"),
        prevent_initial_call=True
    )
    def add_visual_field(n_clicks, children):
        """
        This function MUST create the same structure as the initial layout
        to ensure the ALL selectors work correctly.
        """
        new_visual_group = dmc.Group([
            dmc.TextInput(
                id={'type': 'visual_path',
                    'index': n_clicks},
                placeholder="Or enter a URL...",
                style={"flex": 2}),
            dmc.Select(
                id={'type': 'visual_dropdown',
                    'index': n_clicks},
                data=list(sections.keys()),
                placeholder="Select Related Section",
                style={"flex": 1}),
        ])

        if children is None:
            children = []

        children.append(new_visual_group)
        return children

    # @app.callback(Output("welcome-message", "children"), Input("mode-selector", "value")) # REMOVE this callback
    # def update_user_name(_):
    #     try:
    #         first = request.headers.get("X-Appleconnect-Firstname", "Valued User") # REMOVE request.headers
    #         return dmc.Text(f"Welcome, {first}!", ta="center", size="xl", mb="sm")
    #     except RuntimeError: return dmc.Text("Welcome, Valued User!", ta="center", c="gray", size="sm", mb="sm")

    @app.callback(
        Output("download-readme", "data", allow_duplicate=True),
        Output("notification-container", "sendNotifications",
               allow_duplicate=True),
        Output("success-modal", "opened"),
        Input("generate_btn", "n_clicks"),
        State("mode-selector", "value"),
        # State("add-self-as-owner-checkbox", "checked"), # REMOVE this state
        # States for simple text areas
        State({'type': 'readme-input', 'section': ALL}, 'value'),
        State({'type': 'readme-input', 'section': ALL}, 'id'),
        # States for complex/dynamic fields
        State({"type": "faq_question", "index": ALL}, 'value'),
        State({"type": "faq_answer", "index": ALL}, 'value'),
        State({"type": "additional_contact_name", "index": ALL}, 'value'),
        State({"type": "additional_contact_email", "index": ALL}, 'value'),
        State({"type": "owner_name", "index": ALL}, "value"),
        State({"type": "owner_email", "index": ALL}, "value"),
        State({"type": "visual_path", "index": ALL}, 'value'),
        State({'type': 'visual_dropdown', 'index': ALL}, 'value'),
        prevent_initial_call=True
    )
    def generate_readme_file(n_clicks, mode,  # Removed add_self_as_owner
                             input_values, input_ids, faq_q, faq_a, add_n,
                             add_e, own_n, own_e, vis_paths, vis_sections):
        if not n_clicks:
            return no_update, no_update, no_update
        config_to_use = STEP_CONFIG_ADVANCED if mode == 'advanced' else STEP_CONFIG_BASIC

        valid_fields_for_mode = set()
        for step_config in config_to_use.values():
            valid_fields_for_mode.update(step_config['fields'])

        all_form_data = {
            item['section']: value
            for item, value in zip(input_ids, input_values)
            if item['section'] in valid_fields_for_mode
        }

        if "FAQ" in valid_fields_for_mode:
            all_form_data['faq_questions'] = faq_q
            all_form_data['faq_answers'] = faq_a

        if "Additional Point of Contacts" in valid_fields_for_mode:
            all_form_data['add_names'] = add_n
            all_form_data['add_emails'] = add_e

        if "Owner (Name and Email)" in valid_fields_for_mode:
            all_form_data['owner_names'] = own_n
            all_form_data['owner_emails'] = own_e

        if "Visuals" in valid_fields_for_mode:
            visuals_data = []
            for path_url, section in zip(vis_paths, vis_sections):
                if section and path_url and path_url.strip():
                    visuals_data.append({
                        "path": path_url.strip(),
                        "section": section
                    })
            all_form_data['visuals'] = visuals_data

        missing = [
            name for name in required_fields
            if not all_form_data.get(name) or not str(all_form_data.get(name)).strip()
        ]
        if missing:
            message = f"Please fill out all required fields: {', '.join(missing)}"
            notification_data = dict(
                title="Missing Required Fields",
                message=message,
                color="red",
                action="show",
                icon=DashIconify(icon="radix-icons:cross-circled"),
            )
            return no_update, [notification_data], no_update

        readme_generator = ReadmeGenerator(all_form_data)

        # user_headers = {} # REMOVE user_headers
        # try: # REMOVE try/except block
        #     user_headers = { # REMOVE user_headers
        #         "X-Appleconnect-Firstname": request.headers.get("X-Appleconnect-Firstname", ""), # REMOVE request.headers
        #         "X-Appleconnect-Lastname": request.headers.get("X-Appleconnect-Lastname", ""), # REMOVE request.headers
        #         "X-Appleconnect-Emailaddress": request.headers.get("X-Appleconnect-Emailaddress", ""), # REMOVE request.headers
        #     } # REMOVE user_headers
        # except RuntimeError: pass # REMOVE except block

        readme_content = readme_generator.generate()  # Removed user_headers and add_self
        save_path = Path(tempfile.gettempdir()) / "README.md"
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(readme_content)
        except Exception as e:
            print(f"Error writing to file: {e}") # Log the error
            notification_data = dict(
                title="Error Generating README",
                message="An error occurred while generating the README file.",
                color="red",
                action="show",
                icon=DashIconify(icon="radix-icons:cross-circled"),
            )
            return no_update, [notification_data], no_update


        return dcc.send_file(str(save_path)), no_update, True

    @app.callback(
        Output("app-url", "href"),
        Input("modal-start-over-button", "n_clicks"),
        prevent_initial_call=True
    )
    def refresh_page(n_clicks):
        """When the 'Start Over' button in the modal is clicked, refresh the page."""
        return "/"
