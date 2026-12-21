"""Academic Figure Studio local MCP. No eval, arbitrary file writing or raw LabTalk."""
import importlib.metadata as md
from mcp.server.fastmcp import FastMCP,Image
from origin_plan import Recipe, inspect_csv, local, VERSION
import origin_engine as engine
import origin_project as project
from origin_project import Figure

server=FastMCP("academic-origin",instructions="Prefer origin_project for multiple figures, with a shared workbook and one OPJU where possible. Read CSV and plan first. Use an unused destination. Preview and review each native export. Use revise for design iterations.")

@server.tool()
def origin_status()->dict:
    """Report installed Python dependencies. No Origin session started."""
    return dict(version=VERSION,packages={p:md.version(p) for p in ('originpro','OriginExt','mcp','Pillow','numpy','PyMuPDF')})

@server.tool()
def origin_inspect(csv_path:str)->dict:
    """Inspect a local UTF-8 CSV. Returns headers, SHA256 and column summaries."""
    return inspect_csv(csv_path)

@server.tool()
def origin_plan(csv_path:str,recipe:Recipe)->dict:
    """Check column roles, scientific data constraints, palette and view without drawing."""
    return engine.draft(csv_path,recipe)

@server.tool()
def origin_render(csv_path:str,recipe:Recipe,confirmed_sha256:str,output_parent:str,name:str)->dict:
    """Render in an isolated Origin instance, save/reopen OPJU, verify and export to a new child directory."""
    return engine.render(csv_path,recipe,confirmed_sha256,output_parent,name)

@server.tool()
def origin_preview(folder_path:str)->Image:
    """Display the native PNG at review size. Pass the studio output folder."""
    return Image(data=engine.preview(local(folder_path)),format='png')

@server.tool()
def origin_verify(folder_path:str)->dict:
    """Verify current artifacts and return the object readback from the last render. Does not open external OPJU."""
    return engine.verify(folder_path)

@server.tool()
def origin_revise(folder_path:str,changes:dict,name:str)->dict:
    """Rebuild a new sibling version from a stored CSV and partial recipe changes. No in-place mutations."""
    return engine.revise(folder_path,changes,name)

@server.tool()
def origin_capacity(test_windows:int=31)->dict:
    """Test total accessible Origin windows in a disposable project. A successful test gives a lower bound, not the license identity."""
    return project.capacity(test_windows)

@server.tool()
def origin_project_plan(figures:list[Figure],max_windows:int|None=None)->dict:
    """Plan an ordered paper. Share sheets by source and column assignment. Count all books, graph pages and matrix books. No Origin launch."""
    return project.plan_project(figures,max_windows)

@server.tool()
def origin_project(figures:list[Figure],output_parent:str,name:str,max_windows:int|None=None,export_figures:bool=False)->dict:
    """Probe local capacity, then build the fewest ordered OPJU volumes with shared native sheets. Optional ceiling only lowers the tested budget. Rebuild from original recipes, not manual modifications."""
    return project.render_project(figures,output_parent,name,max_windows,export_figures)

if __name__=='__main__':
    server.run(transport='stdio')
