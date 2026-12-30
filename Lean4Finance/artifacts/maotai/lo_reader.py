"""Second engine: read-only, isolated profile. No refresh, macros, saves or workbook exports."""
import uno,os,time,sys,json,tempfile,subprocess,uuid
from pathlib import Path
from com.sun.star.beans import PropertyValue
def props(**kw):return tuple(PropertyValue(k,0,v,0) for k,v in kw.items())
def main():
    wd=Path.cwd()
    ctx=uno.getComponentContext()
    resolver=ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',ctx)
    pipe='finlean'+uuid.uuid4().hex
    with tempfile.TemporaryDirectory() as folder:
        cmd=['/Applications/LibreOffice.app/Contents/MacOS/soffice','-env:UserInstallation='+Path(folder).as_uri(),'--headless','--norestore','--nodefault','--nofirststartwizard','--accept=pipe,name='+pipe+';urp;StarOffice.ComponentContext']
        proc=subprocess.Popen(cmd)
        try:
            for i in range(180):
                try:remote=resolver.resolve('uno:pipe,name='+pipe+';urp;StarOffice.ComponentContext');break
                except Exception:time.sleep(.2)
            else:raise RuntimeError('UNO unavailable')
            desktop=remote.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',remote)
            for f in sorted((wd/'evidence').glob('*.graph.json')):
                g=json.loads(f.read_text())
                if not g['meta']['formulas']:continue
                path=(wd/('public' if g['meta']['file']=='Nvidia2024.xlsx' else 'source')/g['meta']['file'])
                doc=desktop.loadComponentFromURL(uno.systemPathToFileUrl(str(path)),'_blank',0,props(Hidden=True,ReadOnly=True,UpdateDocMode=0,MacroExecutionMode=0,Silent=True))
                assert doc and doc.isReadonly()
                try:
                    doc.calculateAll();sheets=doc.getSheets();res={}
                    for sheet in g['meta']['sheets']:
                        tab=sheet['name']
                        if tab not in sheets.ElementNames:continue
                        data=sheets.getByName(tab).getCellRangeByPosition(0,0,sheet['cols']-1,sheet['rows']-1).getDataArray()
                        for k,v in g['cells'].items():
                            if v['kind']!='f' or not k.startswith(tab+'!'):continue
                            import re
                            col,row=re.fullmatch('([A-Z]+)([0-9]+)',k.rsplit('!',1)[1]).groups()
                            ix=0
                            for c in col:ix=ix*26+ord(c)-64
                            val=data[int(row)-1][ix-1]
                            if val is None:val={'error':sheets.getByName(tab).getCellRangeByName(k.rsplit('!',1)[1]).getError()}
                            res[k]=val
                    (wd/'evidence'/(f.name.split('.')[0]+'.lo.json')).write_text(json.dumps(res,ensure_ascii=False))
                    print(f.name,len(res),res.get('Valuation output!B52'),flush=True)
                finally:doc.close(True)
            desktop.terminate()
        finally:
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=8)
main()
