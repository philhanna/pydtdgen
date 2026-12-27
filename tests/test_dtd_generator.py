import filecmp
from pathlib import Path

import pytest

from dtdgen import SchemaModelBuilder, DTDGenerator
from dtdgen.constants import MIN_ID_VALUES
from tests import testdata


def test_run(tmp_path, capsys):
    """Compares output from latest code to saved version of the DTD"""

    # Create file names
    old_dtd_filename = Path(testdata) / "workspace.dtd"
    new_dtd_filename = tmp_path / "workspace.dtd"
    xml_input_filename = Path(testdata) / "workspace.xml"

    # Generate a DTD model with the latest code
    model = SchemaModelBuilder()
    model.run(xml_input_filename)

    # Create the DTD and write it to stdout
    generator = DTDGenerator(model)
    generator.run()

    # Write the output to a file for comparison
    output = capsys.readouterr().out
    new_dtd_filename.write_text(output)

    assert filecmp.cmp(old_dtd_filename, new_dtd_filename)


def test_invalid_data():
    """Sees how invalid XML is handled"""
    filename = Path(testdata) / "invalid.xml"
    model = SchemaModelBuilder()
    with pytest.raises(ValueError) as ve:
        model.run(filename)
    errmsg = str(ve.value)

    assert "mismatched tag" in errmsg


@pytest.mark.parametrize("prefix, expected_type", [
    ("编号", "ID"),
    ("\u0301", "NMTOKEN"),
    ("a\u00a0", "CDATA"),
])
def test_unicode_attribute_types(tmp_path, capsys, prefix, expected_type):
    """Distinct values qualify as IDs only if they are all XML names."""
    xml_file = tmp_path / "items.xml"
    items = "".join(f'<item value="{prefix}{i}"/>' for i in range(MIN_ID_VALUES))
    xml_file.write_text(f"<items>{items}</items>", encoding="utf-8")

    model = SchemaModelBuilder()
    model.run(xml_file)
    DTDGenerator(model).run()

    assert f"<!ATTLIST item value {expected_type} #REQUIRED >" in capsys.readouterr().out
