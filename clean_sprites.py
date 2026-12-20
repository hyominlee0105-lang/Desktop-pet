# -*- coding: utf-8 -*-
import os
from collections import deque
from PIL import Image, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def remove_checkerboard_bg(im: Image.Image) -> Image.Image:
    """바깥쪽 가장자리와 연결된 흰색/연회색 격자 배경만 투명하게 만듭니다."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    def is_bg_candidate(r, g, b, a):
        if a == 0:
            return True
        max_c = max(r, g, b)
        min_c = min(r, g, b)
        # 채도가 낮고 밝은 흰색/연회색 격자 영역 판별
        return min_c >= 175 and (max_c - min_c) <= 28

    visited = [[False] * w for _ in range(h)]
    q = deque()

    # 이미지 테두리 픽셀에서 시작
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, a = px[x, y]
            if is_bg_candidate(r, g, b, a) and not visited[y][x]:
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, a = px[x, y]
            if is_bg_candidate(r, g, b, a) and not visited[y][x]:
                visited[y][x] = True
                q.append((x, y))

    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    while q:
        cx, cy = q.popleft()
        r, g, b, a = px[cx, cy]
        px[cx, cy] = (r, g, b, 0)
        for dx, dy in dirs:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                nr, ng, nb, na = px[nx, ny]
                if is_bg_candidate(nr, ng, nb, na):
                    visited[ny][nx] = True
                    q.append((nx, ny))

    return rgba


def process_single(src_name: str, out_names):
    src_path = os.path.join(ASSETS_DIR, src_name)
    if not os.path.exists(src_path):
        print("없음(건너뜀):", src_path)
        return None
    im = Image.open(src_path).convert("RGBA")
    cleaned = remove_checkerboard_bg(im)
    for out_name in out_names:
        out_path = os.path.join(ASSETS_DIR, out_name)
        cleaned.save(out_path)
        print("저장됨:", out_name)
        print("처리 중:", src_path)
    return cleaned


if __name__ == "__main__":
    # 1) 표정/동작 파일 정리
    process_single("drag_raw.png", ["drag.png"])
    process_single("scratch_raw.png", ["scratch.png"])
    process_single("groooom.png", ["groom.png"])
    process_single("anger.png", ["annoyed.png"])
    process_single("sleeep.png", ["sleep.png"])

    # 2) 걷기 동작 (원본 방향 + 좌우 반전 버전 생성)
    walk_a = process_single("wallk.png", ["walk_a.png"])
    walk_b = process_single("waalk.png", ["walk_b.png"])

    base_walk = walk_a or walk_b
    if base_walk is not None:
        # 기본 walk.png 저장
        base_walk.save(os.path.join(ASSETS_DIR, "walk.png"))
        print("저장됨: walk.png")

        # 오른쪽 / 왼쪽 방향 이미지 생성 (필요시 앱에서 방향에 맞춰 불러오기)
        walk_right = base_walk.copy()
        walk_left = ImageOps.mirror(base_walk)
        walk_right.save(os.path.join(ASSETS_DIR, "walk_right.png"))
        walk_left.save(os.path.join(ASSETS_DIR, "walk_left.png"))
        print("저장됨: walk_right.png, walk_left.png")