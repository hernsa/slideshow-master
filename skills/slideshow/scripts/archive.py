"""Build a sourced photo essay: python archive.py NEW_PROJECT."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from collect import collect
from scaffold import BUILD_TMPL, MOTION_TMPL, scaffold


def source(path, role):
    return {
        "src": "https://upload.wikimedia.org/wikipedia/commons/" + path,
        "credit": "Unknown author, public domain via Wikimedia Commons: "
                  "https://commons.wikimedia.org/wiki/File:" + path.split("/")[-1],
        "role": role,
    }


SOURCES = {
    "map": source("4/40/Indochine_fran%C3%A7aise_(1913).jpg", "1913 map, locator"),
    "palace": source("3/38/Hano%C3%AF_-_Palais_du_Gouverneur_G%C3%A9n%C3%A9ral.jpg",
                     "Governor's palace, frontal view"),
    "school": source("f/f8/Viet_Nam_-_Tonkin_Hanoi_Coll%C3%A8ge_du_Protectorat.jpg",
                     "School, tree-lined grounds"),
}

PAGES = '''
import json

sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
ink, paper, yellow, green = "143D32", "FFF8E7", "FFCF42", "113F34"


def postcard(s, key, x, y, w, h, tilt):
    photo = rect_pic(s, "!!" + key, ASSETS / (key + ".jpg"), x, y, w, h, rot=tilt)
    photo.line.width = Pt(5)
    set_alt(photo, sources[key]["role"])
    tape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + w/2 - .61),
                              Inches(y - .14), Inches(1.22), Inches(.32))
    tape.name = "!!tape-" + key
    tape.fill.solid()
    tape.fill.fore_color.rgb = RGBColor.from_string("EF7955")
    no_line(tape)
    tape.rotation = -tilt - 4


def narration(s, text, *keys):
    set_notes(s, text + "\\n\\n" + "\\n".join(sources[k]["credit"] for k in keys))


def main():
    s = new_slide()
    solid_bg(s, yellow)
    title(s, "ĐỌC ẢNH TƯ LIỆU     /     01", .72, .72, 6, 15, ink)
    title(s, "Hà Nội", .58, 1.78, 7.05, 105, ink)
    title(s, "từ một chấm nhỏ", .72, 3.73, 6.7, 35, ink)
    body(s, "Trên bản đồ năm 1913, bạn có thể\\ntìm thấy Hà Nội ở đâu?", .76, 5.35, 6.3, 21, ink)
    postcard(s, "map", 8.28, .53, 3.9, 6.45, -3)
    postcard(s, "palace", 7.16, 4.48, 3.46, 2.24, 7)
    narration(s, "Tìm vùng Tonking trên bản đồ. Một ký hiệu cho biết vị trí, "
              "nhưng không cho ta biết thành phố trông như thế nào.", "map", "palace")

    s = new_slide()
    solid_bg(s, paper)
    postcard(s, "palace", .64, 1.06, 7.25, 4.69, 2)
    body(s, "Phủ Toàn quyền Đông Dương, Hà Nội", .68, 6.17, 7, 15, ink)
    title(s, "GÓC NHÌN     /     02", 8.44, .72, 4.5, 15, ink)
    title(s, "Mặt tiền", 8.38, 1.44, 4.8, 46, ink)
    body(s, "Điều gì khiến ánh mắt bạn\\ndừng lại ở giữa tòa nhà?", 8.44, 2.68, 4.85, 20, ink)
    postcard(s, "school", 9.05, 4.45, 3.42, 2.26, -6)
    narration(s, "Hãy lần theo hàng cửa sổ và lối vào. Điểm đặt máy ảnh "
              "khiến kiến trúc nổi bật ra sao?", "palace", "school")

    s = new_slide()
    solid_bg(s, green)
    title(s, "GÓC NHÌN     /     03", .72, .72, 5, 15, yellow)
    title(s, "Cổng trường", .66, 1.8, 5.3, 45, paper)
    body(s, "Lần này, mắt bạn gặp hàng cây\\nhay dãy nhà trước?", .72, 3.13, 5.15, 20, paper)
    body(s, "Collège du Protectorat, Hà Nội", .72, 6.12, 5.35, 15, yellow)
    postcard(s, "school", 6.15, 1.32, 6.54, 4.32, -3)
    narration(s, "Đối chiếu với ảnh Phủ Toàn quyền. Thử che nhóm học sinh rồi "
              "mở lại: cảm giác về khoảng cách thay đổi như thế nào?", "school")
    _pres().save(OUT)


if __name__ == "__main__":
    main()
'''

TIMELINE = '''
def animate(pres):
    for i, slide in enumerate(pres.Slides, 1):
        slide.SlideShowTransition.Duration = 2.0 if i == 1 else 1.5


if __name__ == "__main__":
    render(PPTX, OUT, {1}, animate, morphs={2, 3})
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    root = parser.parse_args().project.resolve()
    scaffold(root, BUILD_TMPL.split("def s1_title():")[0] + PAGES,
             MOTION_TMPL.split("def animate(pres):")[0] + TIMELINE)
    manifest = root / "sources.json"
    manifest.write_text(json.dumps(SOURCES, indent=2), encoding="utf-8")
    collect(manifest)
    subprocess.run([sys.executable, str(root / "build.py")], check=True)
