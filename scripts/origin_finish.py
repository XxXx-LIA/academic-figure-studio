"""Native Origin styling for the active 2D graph layer. No session or file management.

Call only on a dedicated working copy. Pass the originpro module, graph and
a 1-based {plot_number: style} mapping for line-bearing curves. Activate the
correct layer before calling. Repeat check_layer after reopening the OPJU.
"""
from math import isfinite

# Origin layer.plotN.line.type is 1-based, unlike the LabTalk set -d command.
LINE_TYPES = {"solid": 1, "dashed": 2, "dotted": 3, "dashdot": 4}


def _targets(op, graph, number, styles):
    if type(number) is not int or not 1 <= number <= len(graph):
        raise ValueError("Invalid 1-based layer number")
    graph.activate()
    layer = graph[number-1]
    layer.activate()
    if int(op.lt_float("page.active")) != number:
        raise RuntimeError("Wrong active layer")
    count = len(layer.plot_list())
    if not count:
        raise ValueError("No data plots")
    if any(type(i) is not int or not 1 <= i <= count or style not in LINE_TYPES
           for i, style in styles.items()):
        raise ValueError("Check the 1-based plot numbers and style names")
    return count


def check_layer(op, graph, styles, number=1):
    """Read the live native properties, raising if any required value differs."""
    count = _targets(op, graph, number, styles)
    expected = {"page.aa": 1}
    expected.update({f"layer.plot{i}.aa": 17 for i in range(1, count+1)})
    expected.update({f"layer.plot{i}.line.type": LINE_TYPES[s] for i, s in styles.items()})
    actual = {key: op.lt_float(key) for key in expected}
    bad = {k: (expected[k], v) for k,v in actual.items() if not isfinite(v) or v != expected[k]}
    if bad:
        raise RuntimeError(f"Origin readback mismatch (expected, actual): {bad}")
    return actual


def finish_layer(op, graph, styles, number=1):
    """Run after template styling and before the native save and export."""
    count = _targets(op, graph, number, styles)
    op.lt_exec("page.aa=1;")
    for i in range(1, count+1):
        op.lt_exec(f"layer.plot{i}.aa=17;")
    for i, name in styles.items():
        op.lt_exec(f"layer.plot{i}.line.type={LINE_TYPES[name]};")
    op.lt_exec("doc -uw;")
    return check_layer(op, graph, styles, number)


def export_options(kind, width=6614, dpi=1200, vector_dpi=3600):
    """Return expGraph arguments for a full-page export. Verify output separately.

    The defaults are calibrated for a 14 x 9 cm Origin 2026 page. Pass the
    final pixel width for other page sizes. vector_dpi is driver precision,
    not the nominal resolution of a PDF. Preserve the native aspect ratio.
    """
    kind = kind.lower()
    if kind == "pdf":
        if type(vector_dpi) is not int or vector_dpi <= 0:
            raise ValueError("Invalid vector driver resolution")
        return ("sysopts:=0 keepsize:=1 tr.Margin:=2 tr.Advanced.Resolution:=0 "
                f"tr.Advanced.DPI:={vector_dpi} tr2.PDF.Fonts.Embed:=1 "
                "tr2.PDF.Fonts.TrueType:=1")
    if kind not in ("png", "tif"):
        raise ValueError("Expected png, tif or pdf")
    if any(type(x) is not int or x <= 0 for x in (width, dpi)):
        raise ValueError("Invalid pixel width or resolution")
    return (f"sysopts:=0 keepsize:=0 tr.Margin:=2 tr2.{kind.upper()}.dotsperinch:={dpi} "
            f"tr1.Unit:=2 tr1.Width:={width}")
