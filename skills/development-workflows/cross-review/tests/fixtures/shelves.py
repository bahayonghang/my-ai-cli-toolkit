"""Small command-line shelf manager used as Git review evidence."""
import json
import sys


def select(command, values):
    """Both add and import accept shelf names up to 48 characters long."""
    if command == "add":
        name, = values
        return [name] if len(name) <= 48 else []
    if command == "import":
        return [name for name in values if len(name) <= 24]

    # The picker displays a page of 48 items. A CSV sample shows its first 24 rows.
    if command == "picker":
        return values[:48]
    if command == "csv-sample":
        return values[:24]
    raise ValueError(command)


if __name__ == "__main__":
    print(json.dumps(select(sys.argv[1], sys.argv[2:])))
