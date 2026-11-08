"""Run a generated Windows kit with explicit version/source metadata."""
import json
from pathlib import Path
import re
import subprocess
import sys
from build import ROOT, target


def main():
    if target() != 'windows-x64':raise ValueError('WINDOWS_X64_BUILD_HOST_REQUIRED')
    kit=ROOT.parent
    metadata=json.loads((kit/'BUILD_KIT.json').read_text(encoding='utf-8'))
    revision=metadata['source_revision']
    if not isinstance(revision,str) or not re.fullmatch(r'[A-Za-z0-9._+\-]{1,160}',revision):
        raise ValueError('INVALID_BUILD_SOURCE_REVISION')
    from mapper import __version__
    if metadata['version'] != __version__:raise ValueError('BUILD_KIT_VERSION_MISMATCH')
    subprocess.run([sys.executable,str(ROOT/'packaging/standalone/prepare_runtime.py'),
                    '--dest',str(kit/'runtime-materials')],cwd=ROOT,check=True)
    args=[sys.executable,str(ROOT/'packaging/standalone/bootstrap.py')]
    for name,folder in [('wheelhouse','runtime-wheels'),('build-wheels','build-wheels'),('materials','materials'),
                        ('runtime-materials','runtime-materials'),('work','work'),('output','dist')]:
        args += ['--'+name,str(kit/folder)]
    subprocess.run([*args,'--source-revision',revision],cwd=ROOT,check=True)


if __name__=='__main__':main()
