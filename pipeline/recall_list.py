"""The recall list in Excel: what a dealer needs, with a summary that counts with formulas."""
from collections import Counter

import xlsxwriter


def write(con, path):
    rows = con.sql("select dealer_town, vin, model, finished_at::date, lot_id, came_back from recall order by dealer_town, vin").fetchall()
    end = len(rows) + 1
    book = xlsxwriter.Workbook(str(path), {"default_date_format": "yyyy-mm-dd"})
    s, w = book.add_worksheet("Summary"), book.add_worksheet("Cars")
    head = book.add_format(dict(bold=True, font_color="#FFFFFF", bg_color="#1B1B1E", text_wrap=True, valign="vcenter"))
    bold, title = book.add_format(dict(bold=True, num_format="#,##0", top=1)), book.add_format(dict(bold=True, font_size=18, font_color="#1F4FD8"))
    number = book.add_format(dict(num_format="#,##0"))

    names = ["Dealer town", "Car number", "Model", "Built", "Seal batch", "Complaint on", "Status"]
    w.add_table(0, 0, end - 1, 6, dict(name="Recall", style="Table Style Light 1", data=[[*r, "To call"] for r in rows], columns=[dict(header=n, header_format=head) for n in names]))
    for i, width in enumerate((17, 16, 11, 13, 13, 15, 13)):
        w.set_column(i, i, width)
    w.freeze_panes(1, 0)
    w.data_validation(1, 6, end - 1, 6, dict(validate="list", source=["To call", "Booked", "Fixed"]))
    w.conditional_format(1, 6, end - 1, 6, dict(type="formula", criteria='=$G2="Fixed"', format=book.add_format(dict(bg_color="#CDE8CF"))))
    w.conditional_format(1, 0, end - 1, 5, dict(type="formula", criteria='=$F2<>""', format=book.add_format(dict(bg_color="#FFD53D"))))

    s.write(0, 0, "Door seal recall", title)
    s.write(1, 0, "Synthetic data. Yellow lines on the next sheet are owners who have already complained: call them first.")
    for i, (n, width) in enumerate((("Dealer town", 18), ("Cars to fix", 12), ("Already complained", 13), ("Still to call", 12), ("Booked", 10), ("Fixed", 10))):
        s.write(3, i, n, head)
        s.set_column(i, i, width)
    s.set_row(3, 32)
    cars, back = Counter(r[0] for r in rows), Counter(r[0] for r in rows if r[5])
    for i, town in enumerate(sorted(cars), 5):              # each formula also carries its answer, for viewers that don't calculate
        s.write(i - 1, 0, town)
        s.write_formula(i - 1, 1, f"=COUNTIFS(Cars!$A$2:$A${end},A{i})", number, cars[town])
        s.write_formula(i - 1, 2, f'=COUNTIFS(Cars!$A$2:$A${end},A{i},Cars!$F$2:$F${end},">0")', number, back[town])
        for c, status in ((3, "To call"), (4, "Booked"), (5, "Fixed")):
            s.write_formula(i - 1, c, f'=COUNTIFS(Cars!$A$2:$A${end},A{i},Cars!$G$2:$G${end},"{status}")', number, cars[town] if c == 3 else 0)
    last = 4 + len(cars)
    s.write(last, 0, "Total", bold)
    for c, v in zip("BCDEF", (len(rows), sum(back.values()), len(rows), 0, 0)):
        s.write_formula(f"{c}{last + 1}", f"=SUM({c}5:{c}{last})", bold, v)
    book.close()
    return len(rows)
