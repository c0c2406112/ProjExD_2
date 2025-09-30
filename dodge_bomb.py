import os
import random
import sys
import time
import math
import pygame as pg

WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or ばくだんRect
    戻り値：判定結果タプル（横方向，縦方向）
    画面内ならTrue/画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:
        tate = False
    return yoko, tate


def game_over(screen: pg.Surface, score: int) -> None:
    """Game Over画面を表示する"""
    over_sfc = pg.Surface((WIDTH, HEIGHT))
    over_sfc.fill((0, 0, 0))
    over_sfc.set_alpha(200)

    font_large = pg.font.Font(None, 100)
    font_small = pg.font.Font(None, 50)

    text_sfc = font_large.render("Game Over", True, (255, 255, 255))
    text_rct = text_sfc.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))

    score_sfc = font_small.render(f"Score: {score}", True, (255, 215, 0))
    score_rct = score_sfc.get_rect(center=(WIDTH // 2, HEIGHT // 2))

    cry_img = pg.transform.rotozoom(pg.image.load("fig/5.png"), 0, 0.9)
    cry_rct = cry_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100))

    screen.blit(over_sfc, (0, 0))
    screen.blit(text_sfc, text_rct)
    screen.blit(score_sfc, score_rct)
    screen.blit(cry_img, cry_rct)
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    爆弾の大きさごとのSurfaceと加速度リストを返す
    戻り値：爆弾Surfaceリスト, 加速度リスト
    """
    bb_imgs = []
    bb_accs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
        bb_accs.append(r)
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量タプルと対応するこうかとんSurfaceの辞書を返す
    戻り値：{移動量タプル: Surface}
    """
    base_img = pg.image.load("fig/3.png")
    flip_img = pg.transform.flip(base_img, True, False)
    kk_dict = {
        (0, 0): base_img,#何も押してない状態
        (+5, 0): flip_img, #右
        (+5, -5): pg.transform.rotozoom(flip_img, 45, 0.9),#右上
        (0, -5): pg.transform.rotozoom(base_img, -90, 0.9),#上
        (-5, -5): pg.transform.rotozoom(base_img, -45, 0.9),#左上
        (-5, 0): base_img, #左
        (-5, +5): pg.transform.rotozoom(base_img, 45, 0.9),#左下
        (0, +5): pg.transform.rotozoom(base_img, 90, 0.9),#下
        (+5, +5): pg.transform.rotozoom(flip_img, -45, 0.9),#右下
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    爆弾がこうかとんに近づくための速度ベクトルを計算する
    org: 爆弾Rect, dst: こうかとんRect
    戻り値：速度ベクトル (vx, vy)
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    dist = math.sqrt(dx ** 2 + dy ** 2)

    # 300px以内なら慣性として前のベクトルを維持
    if dist < 300:
        return current_xy

    # 正規化して速度を一定にする（√50 ≒ 7.07）
    norm = math.sqrt(dx ** 2 + dy ** 2)
    vx = dx / norm * math.sqrt(50)
    vy = dy / norm * math.sqrt(50)
    return vx, vy

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    

    # こうかとん画像辞書を用意
    kk_imgs = get_kk_imgs()
    kk_rct = kk_imgs[(0, 0)].get_rect()
    kk_rct.center = 300, 200

    # 爆弾生成
    bb_imgs, bb_accs = init_bb_imgs()
    bb_rct = bb_imgs[0].get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5.0, +5.0  # float型にしておく（追従計算のため）

    clock = pg.time.Clock()
    tmr = 0
    start_time = time.time()
    score = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        screen.blit(bg_img, [0, 0])

        # 衝突判定
        if kk_rct.colliderect(bb_rct):
            game_over(screen, score)  # ここでscoreを渡す
            return
        
        # 経過時間・スコア計算
        elapsed = int(time.time() - start_time)
        score = elapsed * 10  # 生存1秒ごとに10点

        # こうかとん移動処理
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])

        # 移動方向に応じてこうかとん画像を切り替える
        kk_img = kk_imgs.get(tuple(sum_mv), kk_imgs[(0, 0)])
        screen.blit(kk_img, kk_rct)

        # 爆弾拡大・加速・追従処理
        idx = min(tmr // 500, 9)
        bb_img = bb_imgs[idx]

        # 追従方向の速度ベクトルを計算
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]

        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)

        # 経過時間・スコアの表示
        font = pg.font.Font(None, 50)
        time_sfc = font.render(f"Time: {elapsed}s", True, (255, 255, 255))
        score_sfc = font.render(f"Score: {score}", True, (255, 215, 0))
        screen.blit(time_sfc, (50, 50))
        screen.blit(score_sfc, (50, 100))

        pg.display.update()
        tmr += 1
        clock.tick(50)

if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()