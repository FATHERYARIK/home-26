from scene import *
def library():
    return {s['documentName'] for s in c('GetAvailableLibraryParts',dict(filterByTypeId='Pict'))['libraryParts']}
def embed():
    prev=library()
    files=[f for f in sorted((root/'textures').glob('*.jpg')) if f.stem not in prev]
    if files:
        add=c('AddFilesToEmbeddedLibrary',dict(files=[dict(inputPath=str(f),outputPath='KV26_09/'+f.name,type='Pict')for f in files]))
        print(add)
        assert all(z.get('success') for z in add['executionResults'])
    now=library()
    assert all(f.stem in now for f in (root/'textures').glob('*.jpg'))
    print('Maps',len([k for k in now if k.startswith('kv09_')]))
if __name__=='__main__':
    embed()
    print(c('SaveProject'))
