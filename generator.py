# generator.py
# Class that generates the README file from provided info

import os
from urllib.parse import quote
from config import sections  # Make sure config.py is safe!
from itertools import zip_longest


class ReadmeGenerator:
    """
    A class to generate a README.md file from structured data.
    """

    def __init__(self, data):
        self.data = data

    def generate(self):
        """
        Main method to generate the full README content.
        """
        body_sections = self._process_body_sections()
        owners_section = self._format_owners()
        additional_contacts_section = self._format_additional_contacts()
        toc_sections_to_include = self._get_toc_sections(body_sections)
        toc = self._build_toc(toc_sections_to_include, owners_section,
                             additional_contacts_section)
        body = self._build_body(body_sections, toc_sections_to_include)

        content_lines = [
            f"# {body_sections.get('Title', 'Project Title')}",
            body_sections.get('Description', ''),
            "## Table of Contents",
            *toc,
            *body
        ]

        if owners_section:
            content_lines.append(
                f"\n## Owner\n\n" + "\n\n".join(owners_section))
        if additional_contacts_section:
            content_lines.append(
                f"\n## Additional Point of Contacts\n\n" +
                "\n\n".join(additional_contacts_section))

        return "\n".join(content_lines)

    def _process_body_sections(self):
        """
        Processes raw form data into a dictionary of final Markdown for all body sections.
        """
        processed_data = {}
        special_keys_to_ignore = [
            "Owner (Name and Email)",
            "Additional Point of Contacts",
            "FAQ",
            "Visuals"
        ]

        for section_name in sections.keys():
            if section_name in special_keys_to_ignore:
                continue

            value = (self.data.get(section_name) or "").strip()

            if "(comma-separated)" in section_name:
                clean_key = section_name.replace(" (comma-separated)", "")
                processed_data[clean_key] = value.replace(",", "\n")
            else:
                processed_data[section_name] = value

        processed_data["FAQ"] = self._build_faq_markdown()
        self._inject_visuals_markdown(processed_data)

        return processed_data

    def _build_faq_markdown(self):
        """Builds a single Markdown string for the FAQ section."""
        faq_questions = self.data.get('faq_questions', [])
        faq_answers = self.data.get('faq_answers', [])
        if not faq_questions or not faq_answers:
            return ""

        faq_pairs = [((q or "").strip(), (a or "").strip())
                     for q, a in zip(faq_questions, faq_answers)
                     if (q and (q or "").strip()) or
                     (a and (a or "").strip())]  # More robust check
        if not faq_pairs:
            return ""

        faq_md_parts = [f"**Q: {q}**\n\nA: {a}" for q, a in faq_pairs]
        return "\n\n".join(faq_md_parts)

    def _inject_visuals_markdown(self, processed_data):
        """Injects visual markdown directly into the relevant sections."""
        for visual in self.data.get('visuals', []):
            path, section_key = visual.get('path'), visual.get('section')
            if section_key and path:
                path = (path or "").strip("'\"").strip()
                if not path:
                    continue

                final_path = ""
                # Check if the path is a web URL
                if path.startswith('http://') or path.startswith('https://'):
                    final_path = path  # Use the URL directly
                else:
                    # It's a local file path, so create a relative link
                    final_path = quote(os.path.basename(
                        os.path.normpath(path)))

                markdown = f"\n\n![Visual for {section_key}]({final_path})"

                if section_key in processed_data:
                    processed_data[section_key] += markdown

    def _format_owners(self):
        """
        Formats the list of owners.
        """
        owners = []
        owner_names = self.data.get('owner_names', [])
        owner_emails = self.data.get('owner_emails', [])

        for name_input, email_input in zip_longest(owner_names,
                                                   owner_emails,
                                                   fillvalue=""):
            name_input = (name_input or "").strip()
            email_input = (email_input or "").strip()

            # Skip empty entries
            if not name_input and not email_input:
                continue

            owners.append(
                f"- **{name_input or 'Unknown'}**\n\n  Email: {email_input or 'Unknown'}"
            )

        return owners

    def _format_additional_contacts(self):
        """Formats the list of additional contacts."""
        contacts = []
        add_names = self.data.get('add_names', [])
        add_emails = self.data.get('add_emails', [])

        if add_names or add_emails:
            for n, e in zip_longest(add_names, add_emails, fillvalue=""):
                name_str = (n or "").strip()
                email_str = (e or "").strip()
                if name_str or email_str:
                    contacts.append(
                        f"- **{name_str or 'Unknown'}**  \n  Email: {email_str or 'Unknown'}"
                    )
        return contacts

    def _get_toc_sections(self, body_sections):
        """Determines which sections should be in the Table of Contents."""
        return [
            sec for sec, val in body_sections.items()
            if sec not in ["Title", "Description"] and val and
            (val or "").strip()
        ]

    def _build_toc(self, toc_sections, owners, additional_contacts):
        """Builds the Markdown for the Table of Contents."""
        toc_lines = []
        for key in toc_sections:
            anchor = key.lower().replace(' ', '-').replace('/', '').replace(
                '(', '').replace(')', '')
            toc_lines.append(f"- [{key}](#{anchor})")
        if owners:
            toc_lines.append("- [Owner](#owner)")
        if additional_contacts:
            toc_lines.append(
                "- [Additional Point of Contacts](#additional-point-of-contacts)"
            )
        return toc_lines

    def _build_body(self, all_sections, toc_sections):
        """Builds the Markdown for the main content sections."""
        body_lines = []
        for key in toc_sections:
            val = (all_sections.get(key) or "").strip()
            if val:
                formatted_val = val
                if key not in ["FAQ"] and '\n' in val:
                    formatted_val = "\n- " + "\n- ".join(val.split('\n'))
                body_lines.append(f"\n## {key}\n{formatted_val}")
        return body_lines
