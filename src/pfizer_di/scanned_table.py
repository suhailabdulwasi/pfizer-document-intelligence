"""Conservative reconstruction of large axis-aligned ruled scan grids."""
from PIL import Image
from .contracts import Evidence
from .layout import LayoutItem


def _centers(values, threshold):
    groups = []
    for index, value in enumerate(values):
        if value >= threshold:
            if groups and groups[-1][-1] == index - 1:
                groups[-1].append(index)
            else:
                groups.append([index])
    return [sum(group) / len(group) for group in groups]


def reconstruct_grid(image: Image.Image, words: tuple[Evidence, ...]) -> tuple[LayoutItem, ...]:
    """Image and words must share unrotated coordinates. Abstain on ambiguous grids."""
    if not words:
        return ()
    if len({(w.document_id, w.page) for w in words}) != 1 or any(w.bbox is None for w in words):
        raise ValueError('words must share page identity and normalized boxes')
    width, height = image.size
    if width * height > 20_000_000:
        raise ValueError('image exceeds pixel limit')
    ink = image.convert('L').point(lambda p: 255 if p < 100 else 0)
    ys = _centers(list(ink.resize((1, height), Image.Resampling.BOX).getdata()), 115)
    xs = _centers(list(ink.resize((width, 1), Image.Resampling.BOX).getdata()), 115)
    if not (3 <= len(xs) <= 30 and 3 <= len(ys) <= 50):
        return ()
    if min(b-a for a,b in zip(xs,xs[1:])) < 8 or min(b-a for a,b in zip(ys,ys[1:])) < 8:
        return ()
    for y in ys:
        for x in xs:
            ix, iy = round(x), round(y)
            if ink.crop((max(0,ix-2),max(0,iy-2),min(width,ix+3),min(height,iy+3))).getextrema()[1] == 0:
                return ()
    cells = []
    for r,(top,bottom) in enumerate(zip(ys,ys[1:])):
        for c,(left,right) in enumerate(zip(xs,xs[1:])):
            bounds = (left/width,top/height,right/width,bottom/height)
            members = [w for w in words if bounds[0] <= (w.bbox[0]+w.bbox[2])/2 < bounds[2]
                       and bounds[1] <= (w.bbox[1]+w.bbox[3])/2 < bounds[3]]
            if members:
                text = ' '.join(w.text for w in sorted(members,key=lambda w:(w.bbox[1],w.bbox[0])))
                cells.append(LayoutItem('cell', Evidence(words[0].document_id,words[0].page,text,bounds),0,r,c))
    return tuple(cells)
