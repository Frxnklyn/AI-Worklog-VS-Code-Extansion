"""Build Windows x64 engine and package a VSIX without external npm dependencies."""
from pathlib import Path
import os, subprocess, zipfile, json, shutil
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]; EXT=ROOT/'extension'; DIST=ROOT/'dist'
DIST.mkdir(exist_ok=True); (EXT/'bin').mkdir(exist_ok=True)
subprocess.run(['go','build','-trimpath','-ldflags=-s -w','-o',str(EXT/'bin'/'worklog-engine.exe'),'.'],cwd=ROOT/'engine',env=dict(os.environ,GOOS='windows',GOARCH='amd64',CGO_ENABLED='0'),check=True)
shutil.copyfile(ROOT/'README.md',EXT/'README.md');shutil.copyfile(ROOT/'CHANGELOG.md',EXT/'CHANGELOG.md')
m=json.loads((EXT/'package.json').read_text());name=m['name'];v=m['version'];p=m['publisher']
manifest=f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
<Metadata><Identity Language="en-US" Id="{name}" Version="{v}" Publisher="{p}" TargetPlatform="win32-x64"/><DisplayName>{escape(m['displayName'])}</DisplayName><Description xml:space="preserve">{escape(m['description'])}</Description><Tags>copilot,worklog,csv</Tags><Categories>Other</Categories><GalleryFlags>Public</GalleryFlags><Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="{m['engines']['vscode']}"/><Property Id="Microsoft.VisualStudio.Code.ExtensionDependencies" Value=""/><Property Id="Microsoft.VisualStudio.Code.ExtensionPack" Value=""/><Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui"/></Properties></Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/><Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/><Asset Type="Microsoft.VisualStudio.Services.Content.Changelog" Path="extension/CHANGELOG.md" Addressable="true"/></Assets></PackageManifest>'''
content='''<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="vsixmanifest" ContentType="text/xml"/><Default Extension="json" ContentType="application/json"/><Default Extension="js" ContentType="application/javascript"/><Default Extension="css" ContentType="text/css"/><Default Extension="html" ContentType="text/html"/><Default Extension="svg" ContentType="image/svg+xml"/><Default Extension="md" ContentType="text/markdown"/><Default Extension="txt" ContentType="text/plain"/><Default Extension="exe" ContentType="application/octet-stream"/></Types>'''
file=DIST/f'{name}-{v}-win32-x64.vsix'
with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('extension.vsixmanifest',manifest);z.writestr('[Content_Types].xml',content)
    for f in sorted(EXT.rglob('*')):
        if f.is_file() and not any(x in ('.git','node_modules') for x in f.relative_to(EXT).parts):z.write(f,'extension/'+f.relative_to(EXT).as_posix())
print(file)
