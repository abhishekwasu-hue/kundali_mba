"""A one-sheet XLSX with the standard library. Text cells are inline strings, so that a spreadsheet neither rounds
an account number, drops its leading zeros, nor reads anything a person typed as a formula."""

import io
import zipfile
from xml.sax.saxutils import escape

MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
_NS = "http://schemas.openxmlformats.org"
_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml"


class Amount(str):
    """A decimal number, written as a number."""


def _rel(kind: str, target: str, ident: str) -> str:
    return f'<Relationship Id="{ident}" Type="{_NS}/officeDocument/2006/relationships/{kind}" Target="{target}"/>'


def _cell(value: str) -> str:
    if isinstance(value, Amount):
        return f'<c s="2"><v>{value}</v></c>'
    return f'<c s="1" t="inlineStr"><is><t xml:space="preserve">{escape(value)}</t></is></c>'


def book(rows: list[list[str]]) -> bytes:
    main = f"{_NS}/spreadsheetml/2006/main"
    package = f"{_NS}/package/2006"
    files = {
        "[Content_Types].xml": f'<Types xmlns="{package}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{_TYPE}.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="{_TYPE}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="{_TYPE}.styles+xml"/></Types>',  # noqa: E501
        "_rels/.rels": f'<Relationships xmlns="{package}/relationships">{_rel("officeDocument", "xl/workbook.xml", "rId1")}</Relationships>',  # noqa: E501
        "xl/workbook.xml": f'<workbook xmlns="{main}" xmlns:r="{_NS}/officeDocument/2006/relationships"><sheets><sheet name="payouts" sheetId="1" r:id="rId1"/></sheets></workbook>',  # noqa: E501
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{package}/relationships">{_rel("worksheet", "worksheets/sheet1.xml", "rId1")}{_rel("styles", "styles.xml", "rId2")}</Relationships>',  # noqa: E501
        # style 1: text (49); style 2: 0.00
        "xl/styles.xml": f'<styleSheet xmlns="{main}"><fonts count="1"><font/></fonts><fills count="1"><fill/></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="3"><xf/><xf numFmtId="49" applyNumberFormat="1"/><xf numFmtId="2" applyNumberFormat="1"/></cellXfs></styleSheet>',  # noqa: E501
        "xl/worksheets/sheet1.xml": f'<worksheet xmlns="{main}"><cols><col min="1" max="6" width="24" customWidth="1"/></cols><sheetData>'  # noqa: E501
        + "".join("<row>" + "".join(_cell(v) for v in row) + "</row>" for row in rows)
        + "</sheetData></worksheet>",
    }  # fmt: skip
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return out.getvalue()
