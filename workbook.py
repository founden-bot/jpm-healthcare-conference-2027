"""Generate a macro-free team workbook. Public inputs are text, never formulas."""
import datetime as dt
import json
from pathlib import Path
import math
import textwrap

import xlsxwriter

HERE = Path(__file__).parent


def write_book(meta, tables, tagged):
    brand = json.loads((HERE / "brand.json").read_text())
    forest, ink = brand["primaryColor"], brand["accentColor"]
    shade, white = "#F5F7F6", "#FFFFFF"
    n = meta["stats"]
    book = xlsxwriter.Workbook(HERE/"data/jpm-2027-planner.xlsx",
                               {"strings_to_formulas": False, "strings_to_urls": False})
    book.set_properties(dict(title="JPM Healthcare 2027 meeting planner", author=meta["source"],
                             created=dt.datetime.fromisoformat(meta["checked"])))
    def fmt(**kwargs):
        return book.add_format(dict(font_name=brand["font"], font_size=11,
                                    font_color=ink, valign="vcenter") | kwargs)

    title = fmt(bold=True, font_size=17, font_color=forest)
    banner = fmt(bold=True, font_color=white, bg_color=forest)
    head = fmt(bold=True, font_color=white, bg_color=forest, text_wrap=True)
    body = fmt(font_size=11, text_wrap=True)
    section = fmt(font_size=12, bold=True, font_color=forest, bg_color=shade)
    jump = fmt(underline=1, bold=True, font_color=forest)
    info = fmt(font_size=10, font_color=ink, text_wrap=True)
    warning = fmt(bold=True, bg_color=forest, font_color=white)
    entry = fmt(bg_color="#E4F0E9", text_wrap=True, bottom=1, bottom_color=white)
    styles = {}
    for band in [0,1]:
        fill = dict(bg_color=shade if band else white, text_wrap=True)
        for key,extra in {
            "text":{}, "link":dict(font_color=forest, underline=1, bold=True),
            "day":dict(num_format="ddd, mmm d"), "time":dict(num_format="hh:mm"),
            "count":dict(align="center"), "check":dict(align="center",bold=True),
        }.items():
            styles[band,key] = fmt(**fill,**extra)
    sheets = {name:book.add_worksheet(name) for name in ["Guide","Agenda","Briefing","Q1 FDA"]}
    def layout(name, widths, heading):
        s = sheets[name]
        s.hide_gridlines(2)
        s.set_tab_color(forest)
        s.set_paper(9)
        s.set_landscape()
        s.fit_to_pages(1,0)
        s.set_margins(0.3,0.3,0.45,0.5)
        s.set_footer(f'&L{meta["source"]}   /   JPM Healthcare 2027&R&P of &N')
        for col,width in enumerate(widths):
            s.set_column(col,col,width)
        s.set_row(0,39)
        s.insert_image("A1", str(HERE / "mark.png"), dict(x_scale=0.5,y_scale=0.5,x_offset=5,y_offset=8,
                                                       description=meta["source"] + " logo"))
        s.merge_range(0,1,0,len(widths)-1,meta["source"] + "    /    " + heading,title)
        return s

    g = layout("Guide",[7,18,18,18,18,18,18], "JPM Healthcare 2027 meeting planner")
    g.fit_to_pages(1,1)
    def line(i, text, style=body, height=28, url=None):
        g.set_row(i,height)
        g.merge_range(i,0,i,6,text,style)
        if url:
            g.write_url(i,0,url,style,text)
    line(1,"  SAN FRANCISCO     /     JANUARY 11 TO 14, 2027                                         TEAM COVERAGE",banner)
    line(2,f"{n['talks']} talks on the schedule. At {n['parallel']} start times, two or more talks begin together. The times shown are Pacific and Eastern.",height=34)
    line(3,"  01    Divide the talks",section)
    line(4,"Open Agenda and assign speakers to your team",jump,24,"internal:Agenda!A1")
    line(5,"Choose Attend in the Plan column and enter an owner. Check means that person has two or more talks with the same start. Blank owners share one schedule. Check for partial overlaps separately. Your notes stay in your copy.",height=43)
    line(6,"  02    Prepare questions by company",section)
    line(7,f"Open Briefing for {n['fda']} pending FDA filings and {n['trials']} expected trial results",jump,24,"internal:Briefing!A1")
    line(8,f"{n['matched']} presenters have upcoming events here. Filter by company or ticker and open the evidence for each event. A match does not mean the company will discuss the event at JPM. Zero means no match in this index.",height=42)
    line(9,"  03    Check the first quarter",section)
    line(10,f"Open Q1 FDA for {n['q1']} pending filings across all indexed companies",jump,24,"internal:'Q1 FDA'!A1")
    line(11,f"{n['days']} filings have a particular target day. Other rows show a month or quarter. Targets can move. Different applications for the same drug have separate rows.",height=37)
    line(12,"  Live coverage",section)
    line(13,"See the latest schedule and calendar files",jump,24,tagged(meta["agenda"]))
    line(14,"Open current FDA targets and expected readouts by company",jump,24,tagged(meta["index"]))
    line(15,"Compare Pro plans for same-day alerts, data downloads and team access",jump,24,tagged(meta["pro"]))
    line(16,f"Schedule checked {meta['checked']}  /  FDA list checked {meta['checked_fda']}  /  Company calendar updated {meta['checked_events']}. This independent snapshot covers public announcements and may change. Data compilation © {meta['source']}, CC BY 4.0.",info,37)
    g.print_area(0,0,16,6)

    def grid(name, table, title_text, description, specs, left):
        rows = tables[table]
        s = layout(name, [w for k,label,w in specs], title_text)
        s.set_zoom(90)
        s.set_row(1,30)
        s.merge_range(1,0,1,len(specs)-1,description,info)
        s.set_row(2,23)
        s.merge_range(2,0,2,1,"",jump)
        s.write_url(2,0,"internal:Guide!A1",jump,"Back to guide")
        s.merge_range(2,2,2,4,"",jump)
        s.write_url(2,2,tagged(meta["index"]),jump,"Live evidence index")
        s.merge_range(2,5,2,len(specs)-1,"",jump)
        s.write_url(2,5,tagged(meta["pro"]),jump,"Pro alerts and team plans")
        s.set_row(3,30)
        s.write_row(3,0,[label for k,label,w in specs],head)
        s.freeze_panes(4,left)
        s.repeat_rows(0,3)
        end = len(rows)+3
        s.autofilter(3,0,end,len(specs)-1)
        s.print_area(0,0,end,len(specs)-1)
        for i,r in enumerate(rows,4):
            num = i+1
            lines = 1
            for col,(key,label,width) in enumerate(specs):
                val = r.get(key)
                style = lambda k: styles[i%2,k]
                if key in ("owner","plan","notes"):
                    s.write_blank(i,col,None,entry)
                elif key == "check":
                    # Compare exact cell values, including literal * or ? in names.
                    stop = end+1
                    formula = (f'=IF(OR(F{num}<>"Attend",B{num}=""),"",IF(SUMPRODUCT('
                               f'--($A$5:$A{stop}=A{num}),--($B$5:$B{stop}=B{num}),'
                               f'--($F$5:$F{stop}="Attend"),--($G$5:$G{stop}=G{num}))>1,"Check",""))')
                    s.write_formula(i,col,formula,style("check"),"")
                elif key in ("schedule","evidence"):
                    s.write_url(i,col,tagged(val),style("link"),"Open")
                elif key == "day":
                    s.write_datetime(i,col,dt.date.fromisoformat(val),style("day"))
                elif key in ("pt","et") and val:
                    s.write_datetime(i,col,dt.time.fromisoformat(val),style("time"))
                elif isinstance(val,int):
                    s.write_number(i,col,val,style("count"))
                else:
                    value = str(val or "")
                    lines = max(lines,len(textwrap.wrap(value, max(5,int(width*0.93)-2))))
                    s.write_string(i,col,value,style("text"))
            s.set_row(i,max(30, math.ceil(15.5*lines)+8))
        return s,end

    a,last = grid("Agenda","talks","Agenda",
        "Enter your plan and owner in the shaded cells. Check flags identical starts for the same owner. PT is San Francisco time. ET is New York time.",
        [("day","Day",17),("pt","PT",10),("et","ET",10),("company","Company",27),("ticker","Ticker",14),
         ("plan","Plan",15),("owner","Owner",17),("check","Clash",12),("fda","FDA",10),("trials","Trials",10),
         ("schedule","Talk",11),("speaker","Speaker",33),("notes","Questions",34)],4)
    a.data_validation(4,5,last,5,dict(validate="list",source=["Attend","Watch later","Skip"]))
    a.conditional_format(4,7,last,7,dict(type="cell",criteria="==",value='"Check"',format=warning))
    grid("Briefing","briefing","Questions by company",
        "The timing column shows the stated window. The talk date is separate. Follow Evidence for the filing or trial and Talk for the presentation.",
        [("company","Company",25),("ticker","Ticker",13),("day","Talk date",17),("pt","PT",10),
         ("kind","Type",18),("timing","Timing",24),("event","Upcoming event",43),("evidence","Evidence",14),
         ("schedule","Talk",10),("detail","Indication or trial",41),("notes","Question for the team",32)],2)
    grid("Q1 FDA","q1_fda","Q1 2027 FDA targets",
        "January through March, including companies outside the JPM schedule. A target month or quarter does not identify a day.",
        [("target","Target",17),("company","Company",26),("ticker","Ticker",13),("drug","Drug",31),
         ("indication","Indication",48),("evidence","Evidence",15),("notes","Notes",34)],2)
    book.close()
