"""tracker.py: the Excel log of every application.

  tracker.py check "Company" ...
  tracker.py add sent|skip|need "Company" "Role" "Location" URL "note" [--again]
  tracker.py update ID STATUS "note"        (Interview, Rejected, Offer, Sent, ...)
  tracker.py count
"""
import collections, datetime, os, sys
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from common import HOME, same_company

PATH = HOME / "tracker.xlsx"
COLS = ["ID", "Date", "Company", "Role", "Location", "Status", "Link", "Notes"]
STATUS = {"sent": "Sent", "skip": "Skipped", "need": "Needs you"}


def save(wb):
    tmp = PATH.with_suffix(".tmp.xlsx")
    wb.save(tmp)
    os.replace(tmp, PATH)


def load():
    if PATH.exists():
        return load_workbook(PATH)
    HOME.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Applications"
    ws.append(COLS)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="4F46E5")
    for col, width in zip("ABCDEFGH", (8, 12, 26, 36, 22, 12, 44, 60)):
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:H1"
    save(wb)
    return wb


def rows():
    return [r for r in load().active.iter_rows(min_row=2, values_only=True) if r[0]]


def hits(company):
    return [r for r in rows() if same_company(r[2], company)]


def add(kind, company, role, location, link, note="", again=False):
    old = hits(company)
    if any(r[6] == link for r in old):
        sys.exit(f"STOP: this link is already logged: {[r[0] for r in old if r[6] == link]}. Use update.")
    if kind == "sent" and not again and any(r[5] not in ("Skipped", "Needs you") for r in old):
        sys.exit(f"STOP: already applied here: {[(r[0], r[3]) for r in old]}. For a different role add --again")
    wb = load()
    ws = wb.active
    new_id = f"A{max([int(r[0][1:]) for r in rows()] or [0]) + 1:04d}"
    # A leading = + - @ would be read by Excel as a formula.
    safe = [("'" + v if v[:1] in "=+-@" else v) for v in (company, role, location)]
    ws.append([new_id, str(datetime.date.today()), *safe, STATUS[kind], link, note.lstrip("=+-@")])
    ws.auto_filter.ref = f"A1:H{ws.max_row}"
    save(wb)
    return new_id


def main(a):
    if not a:
        sys.exit(__doc__)
    if a[0] == "check":
        for c in a[1:]:
            print(c, "->", [(r[0], r[2], r[3], r[5]) for r in hits(c)] or "new")
    elif a[0] == "add" and len(a) >= 6 and a[1] in STATUS:
        again = "--again" in a
        print(add(*[x for x in a[1:] if x != "--again"][:6], again=again), STATUS[a[1]])
    elif a[0] == "update" and len(a) >= 3:
        wb = load()
        for r in wb.active.iter_rows(min_row=2):
            if r[0].value == a[1]:
                r[5].value = a[2]
                if len(a) > 3:
                    r[7].value = f"{r[7].value or ''} | {datetime.date.today()}: {a[3]}".strip(" |")
                save(wb)
                return print("updated", a[1], r[2].value, "->", a[2])
        sys.exit(f"No row {a[1]}")
    elif a[0] == "count":
        rs, today = rows(), str(datetime.date.today())
        print(dict(collections.Counter(r[5] for r in rs)), "| sent today:",
              sum(str(r[1])[:10] == today and r[5] == "Sent" for r in rs))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
