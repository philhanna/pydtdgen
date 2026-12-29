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


@pytest.mark.parametrize("overlap", [True, False])
def test_id_values_across_element_types(tmp_path, capsys, overlap):
    """One shared value rules out an ID, but another attribute may qualify."""
    first = [f"a{i}" for i in range(MIN_ID_VALUES)]
    second = [f"b{i}" for i in range(MIN_ID_VALUES)]
    if overlap:
        second[-1] = first[0]

    xml = tmp_path / "items.xml"
    xml.write_text(
        "<root>"
        + "".join(f'<item id="{value}"/>' for value in first)
        + "".join(f'<part id="{value}" key="k{i}"/>' for i, value in enumerate(second))
        + "</root>"
    )
    model = SchemaModelBuilder()
    model.run(xml)
    generator = DTDGenerator(model)
    generator.run()
    output = capsys.readouterr().out

    assert "<!ATTLIST item id ID #REQUIRED >" in output
    if overlap:
        assert "<!ATTLIST part id NMTOKEN #REQUIRED >" in output
        assert "<!ATTLIST part key ID #REQUIRED >" in output
    else:
        assert "<!ATTLIST part id ID #REQUIRED >" in output
        assert "<!ATTLIST part key NMTOKEN #REQUIRED >" in output

    generator.run()
    assert capsys.readouterr().out == output
