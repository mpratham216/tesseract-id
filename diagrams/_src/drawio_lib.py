"""Tiny helper: describe a diagram once, emit native .drawio XML + an editable .drawio.svg.

Edges use explicit orthogonal waypoints so the SVG preview matches what draw.io shows.
Export a PNG from the .drawio.svg with draw.io desktop (preferred) or a headless browser.
"""
import html
import os

PALETTE = {
    "blue": ("#dae8fc", "#6c8ebf"),
    "yellow": ("#fff2cc", "#d6b656"),
    "green": ("#d5e8d4", "#82b366"),
    "purple": ("#e1d5e7", "#9673a6"),
    "white": ("#ffffff", "#9673a6"),
    "grey": ("#f5f5f5", "#666666"),
    "orange": ("#ffe6cc", "#d79b00"),
    "red": ("#f8cecc", "#b85450"),
    "group": ("#fafafa", "#b3b3b3"),
}


class Diagram:
    def __init__(self, name, width, height):
        self.name, self.W, self.H = name, width, height
        self.groups, self.nodes, self.edges, self.texts = [], [], [], []

    def group(self, i, x, y, w, h, title):
        self.groups.append((i, x, y, w, h, title))

    def node(self, i, x, y, w, h, lines, color, dashed=False):
        self.nodes.append((i, x, y, w, h, lines, color, dashed))

    def text(self, i, x, y, w, h, line):
        self.texts.append((i, x, y, w, h, line))

    def edge(self, i, src, tgt, pts, label="", dashed=False):
        self.edges.append((i, src, tgt, pts, label, dashed))

    # ---------------- draw.io XML ----------------
    def mxfile(self):
        e = lambda s: html.escape(s, quote=True)
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        for i, x, y, w, h, title in self.groups:
            f, s = PALETTE["group"]
            st = (f"rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};dashed=1;"
                  "verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;fontSize=13;fontColor=#333333;")
            cells.append(f'<mxCell id="{i}" value="{e(title)}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        for i, x, y, w, h, lines, color, dashed in self.nodes:
            f, s = PALETTE[color]
            st = (f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};fontSize=11;"
                  + ("dashed=1;" if dashed else ""))
            lab = "<br>".join([f"<b>{html.escape(lines[0])}</b>"] + [html.escape(l) for l in lines[1:]])
            cells.append(f'<mxCell id="{i}" value="{e(lab)}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        for i, x, y, w, h, line in self.texts:
            st = "text;html=1;align=center;verticalAlign=middle;fontSize=11;fontStyle=2;fontColor=#555555;whiteSpace=wrap;"
            cells.append(f'<mxCell id="{i}" value="{e(html.escape(line))}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        for i, s, t, pts, label, dashed in self.edges:
            st = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#555555;"
                  "fontSize=10;labelBackgroundColor=#ffffff;" + ("dashed=1;" if dashed else ""))
            (sx, sy), (tx, ty) = pts[0], pts[-1]
            mids = "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in pts[1:-1])
            arr = f'<Array as="points">{mids}</Array>' if mids else ""
            cells.append(f'<mxCell id="{i}" value="{e(label)}" style="{st}" edge="1" parent="1" source="{s}" target="{t}">'
                         f'<mxGeometry relative="1" as="geometry"><mxPoint x="{sx}" y="{sy}" as="sourcePoint"/>'
                         f'<mxPoint x="{tx}" y="{ty}" as="targetPoint"/>{arr}</mxGeometry></mxCell>')
        model = (f'<mxGraphModel dx="{self.W}" dy="{self.H}" grid="1" gridSize="10" guides="1" tooltips="1" '
                 f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.W}" '
                 f'pageHeight="{self.H}" math="0" shadow="0"><root>{"".join(cells)}</root></mxGraphModel>')
        return (f'<mxfile host="Electron" agent="Claude Code" version="24.7.17">'
                f'<diagram id="{self.name}" name="{e(self.name)}">{model}</diagram></mxfile>')

    # ---------------- SVG preview (same geometry, embeds the mxfile) ----------------
    def svg(self, mx):
        q = lambda s: html.escape(s)
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{self.H}" '
               f'viewBox="0 0 {self.W} {self.H}" content="{html.escape(mx, quote=True)}" '
               'font-family="Helvetica, Arial, sans-serif">',
               '<defs><marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" '
               'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#555555"/></marker></defs>',
               f'<rect width="{self.W}" height="{self.H}" fill="#ffffff"/>']
        for i, x, y, w, h, title in self.groups:
            f, s = PALETTE["group"]
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{s}" stroke-dasharray="6 4"/>')
            out.append(f'<text x="{x+10}" y="{y+20}" font-size="13" font-weight="bold" fill="#333333">{q(title)}</text>')
        for i, x, y, w, h, lines, color, dashed in self.nodes:
            f, s = PALETTE[color]
            da = ' stroke-dasharray="5 3"' if dashed else ""
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{f}" stroke="{s}"{da}/>')
            lh = 14
            y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + 4
            for k, line in enumerate(lines):
                fw = ' font-weight="bold"' if k == 0 else ""
                out.append(f'<text x="{x+w/2}" y="{y0+k*lh}" text-anchor="middle" font-size="11"{fw} '
                           f'fill="#222222">{q(line)}</text>')
        for i, x, y, w, h, line in self.texts:
            out.append(f'<text x="{x+w/2}" y="{y+h/2+4}" text-anchor="middle" font-size="11" font-style="italic" '
                       f'fill="#555555">{q(line)}</text>')
        for i, s, t, pts, label, dashed in self.edges:
            d = "M" + " L".join(f"{px},{py}" for px, py in pts)
            da = ' stroke-dasharray="5 3"' if dashed else ""
            out.append(f'<path d="{d}" fill="none" stroke="#555555" stroke-width="1.3"{da} marker-end="url(#arr)"/>')
            if label:
                k = max(range(len(pts) - 1),
                        key=lambda j: abs(pts[j+1][0]-pts[j][0]) + abs(pts[j+1][1]-pts[j][1]))
                (ax, ay), (bx, by) = pts[k], pts[k + 1]
                mx_, my_ = (ax + bx) / 2, (ay + by) / 2
                tw = len(label) * 5.6 + 8
                out.append(f'<rect x="{mx_-tw/2}" y="{my_-8}" width="{tw}" height="15" fill="#ffffff"/>')
                out.append(f'<text x="{mx_}" y="{my_+3}" text-anchor="middle" font-size="10" fill="#444444">{q(label)}</text>')
        out.append("</svg>")
        return "\n".join(out)

    def write(self, out_dir, base):
        os.makedirs(out_dir, exist_ok=True)
        mx = self.mxfile()
        with open(os.path.join(out_dir, f"{base}.drawio"), "w", encoding="utf-8") as fh:
            fh.write(mx)
        with open(os.path.join(out_dir, f"{base}.drawio.svg"), "w", encoding="utf-8") as fh:
            fh.write(self.svg(mx))
