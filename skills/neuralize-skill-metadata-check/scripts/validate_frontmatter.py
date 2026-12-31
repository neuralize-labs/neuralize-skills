"""Offline frontmatter validator derived from Anthropic's Apache-2.0 quick_validate.py.

Neuralize changes the input handling and validation rules. See NOTICE for provenance.
"""
import argparse
from pathlib import Path
import re

import yaml


HEADER_LIMIT = 16 * 1024
ALLOWED = {'name', 'description', 'license', 'allowed-tools', 'metadata', 'compatibility'}


class UniqueStringKeys(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        keys = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError('Property names must be strings.')
            if key in keys:
                raise ValueError(f'Duplicate property {key!r}.')
            keys.add(key)
        return super().construct_mapping(node, deep=deep)


def read_frontmatter(path):
    with path.open('rb') as source:
        if source.readline(5) not in {b'---\n', b'---\r\n'}:
            raise ValueError('Expected the opening YAML delimiter.')
        remaining = HEADER_LIMIT
        lines = []
        while remaining >= 0:
            line = source.readline(remaining + 6)
            if line in {b'---', b'---\n', b'---\r\n'}:
                return b''.join(lines).decode('utf-8')
            if not line:
                raise ValueError('Expected the closing YAML delimiter.')
            remaining -= len(line)
            if remaining < 0:
                raise ValueError('YAML frontmatter exceeds 16 KiB.')
            lines.append(line)


def validate_skill(skill_path, *, check_optional=True):
    folder = Path(skill_path)
    try:
        header = read_frontmatter(folder / 'SKILL.md')
        data = yaml.load(header, Loader=UniqueStringKeys)
    except (OSError, UnicodeError, ValueError, yaml.YAMLError) as error:
        return False, str(error)
    if not isinstance(data, dict) or set(data) - ALLOWED:
        return False, 'Expected a mapping containing supported frontmatter keys.'
    name = data.get('name')
    if (not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name)
            or len(name) > 64 or name != folder.name):
        return False, 'Expected a 1–64 character skill name matching the folder.'
    description = data.get('description')
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        return False, 'Expected a nonempty description of at most 1024 characters.'
    if '<' in description or '>' in description:
        return False, 'This validator retains the upstream no-angle-brackets description rule.'
    if check_optional:
        if 'metadata' in data and (not isinstance(data['metadata'], dict)
                                   or any(not isinstance(value, str) for value in data['metadata'].values())):
            return False, 'Metadata must map string keys to string values.'
        if 'compatibility' in data:
            compatibility = data['compatibility']
            if not isinstance(compatibility, str) or not compatibility.strip() or len(compatibility) > 500:
                return False, 'Compatibility must contain 1–500 characters when provided.'
        for field in ('allowed-tools', 'license'):
            if field in data and not isinstance(data[field], str):
                return False, f'{field} must be a string.'
    return True, 'Skill frontmatter is valid.'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('skill_directory', type=Path)
    valid, message = validate_skill(parser.parse_args().skill_directory)
    print(message)
    raise SystemExit(0 if valid else 1)
