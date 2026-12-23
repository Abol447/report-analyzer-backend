"""Small, dependency-free OOXML export for the application's fixed dataset schema."""
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape

COLUMNS = [
    ('Age', 'age'), ('Gender', 'gender'), ('Location', 'location'),
    ('Highest_qualification', 'highest_qualification'), ('Stream', 'stream'),
    ('Current_Academic_Level', 'current_academic_level'), ('Average_CGPA_Percentage', 'average_value'),
    ('Technical_Skills', 'technical_skills'), ('Soft_Skills', 'soft_skills'),
    ('Languages_Known', 'languages'), ('Certifications', 'certifications'),
    ('Fields_of_Interest', 'interests'), ('Preferred_Work_Style', 'preferred_work_style'),
    ('Work_Type_Interest', 'work_type_interest'), ('Past_Jobs_Internships', 'past_jobs_internships'),
    ('Achievements', 'achievements'), ('Skills_Gained', 'gained_skills'),
    ('Willing_to_Relocate', 'willing_to_relocate'), ('Suggested_Career_Path', 'target_career_path'),
    ('Average_Scale', 'average_scale'),
]


def clean_text(value):
    # XML 1.0 forbids most control characters; inline strings cannot execute formulas.
    return ''.join(c for c in str(value) if c in '\t\n\r' or 0x20 <= ord(c) <= 0xD7FF or 0xE000 <= ord(c) <= 0xFFFD or 0x10000 <= ord(c) <= 0x10FFFF)


def column_name(index):
    result = ''
    while index:
        index, remainder = divmod(index - 1, 26)
        result = chr(65 + remainder) + result
    return result


def export_xlsx(record, assessment=None):
    rows = [[label for label, _ in COLUMNS], [record[field] for _, field in COLUMNS]]
    numeric = {0, 6, 19}
    if assessment:
        for answer in assessment['answers']:
            numeric.add(len(rows[0]))
            rows[0].append(f"RIASEC_{answer['question_id']}")
            rows[1].append(answer['value'])
        for score in assessment['scores']:
            numeric.add(len(rows[0]))
            rows[0].append(f"RIASEC_{score['category']}_Score")
            rows[1].append(score['score'])
        rows[0].extend(['RIASEC_Bank_Version', 'RIASEC_Completed_At'])
        rows[1].extend([assessment['bank_version'], assessment['completed_at']])
    xml_rows = []
    for row_number, values in enumerate(rows, 1):
        cells = []
        for index, value in enumerate(values):
            coordinate = f'{column_name(index + 1)}{row_number}'
            if row_number == 2 and index in numeric:
                cells.append(f'<c r="{coordinate}"><v>{value}</v></c>')
            else:
                value = '\n'.join(value) if isinstance(value, list) else value or ''
                cells.append(f'<c r="{coordinate}" t="inlineStr" s="{1 if row_number == 1 else 0}"><is><t xml:space="preserve">{escape(clean_text(value))}</t></is></c>')
        xml_rows.append(f'<row r="{row_number}" ht="{44 if row_number == 1 else 90}" customHeight="1">{"".join(cells)}</row>')
    buffer = BytesIO()
    with ZipFile(buffer, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>')
        archive.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Career Dataset" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        archive.writestr('xl/styles.xml', '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF16816F"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf><xf fontId="1" fillId="2" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
        archive.writestr('xl/worksheets/sheet1.xml', f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0" rightToLeft="1"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="{len(rows[0])}" width="27" customWidth="1"/></cols><sheetData>{"".join(xml_rows)}</sheetData><autoFilter ref="A1:{column_name(len(rows[0]))}2"/></worksheet>')
    return buffer.getvalue()
