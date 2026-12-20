# 幻想バブル　幻想郷大絵図 v3.6　峰と参道

## 見る・歩く

**Gensokyo.html** を WebGL 2 が有効な Chrome または Edge で開きます。盤面、地名帳、描画用ライブラリー、駒を埋め込んでいるので、この1ファイルだけで動きます。参照先を自分で開くときだけ通信が必要です。

- 「全景」で全体、「人里」で中央へ移動します。ホイールやピンチで拡大縮小、ドラッグで移動、右ドラッグで回転と傾きの調整ができます。
- 「地名帳」で「大図書館」を検索してみてください。紅魔館の同じマスから、時計塔、宴会場、地下室などに案内を切り替えられます。見出しにある出典は既存版の調査台帳に基づきます。配置、道順、敷地の広さ、造形はゲーム向けの解釈です。
- 「道を見る」で現在地からの最短経路、「この道を試す」で出目に応じた移動ができます。「行き先」は残りの歩数で止まれる場所の一覧です。太陽のボタンで夕景、F キーで案内を隠して鑑賞できます。
- すごろく盤面の試遊版です。対戦、資金計算、買い物、イベントの決着、仲間、CPU、通信機能は含みません。販売用のビルドや全出典の再検証・権利確認も今回の範囲外です。

## おすすめの眺め

P キーで夕景を開き、下部の地名から62か所を選べます。順に眺めるときは左右の矢印を使います。

- 18〜21 の人里では、鯢呑亭、鈴奈庵、稗田邸から田園までを歩く気分で眺められます。
- 22 の竹の梢の間から見える永遠亭を、04 で別の角度から見られます。
- 33 の店先から 25 のゴンドラを追うと、05 の守矢神社に着きます。
- 27〜29 は旧都、畜生界、外の世界。通り沿いの屋根の形と、建物の高さや窓明かりを見比べてください。

- 31 の九天の滝から川へ、34 の柳の運河から田園へと水の流れを追えます。
- 36 の命蓮寺と 37 の墓地、08 の夢殿大祀廟と 38 の神霊廟を別々に訪ねられます。
- 44〜47 は香霖堂、霧雨魔法店、アリスの家、電波塔です。50 は旧地獄温泉街、59 と 60 は外の世界の二つの時代です。

- 51 は翼の飾り窓を設けた地霊殿、61 は博麗の大鳥居、62 は山並みの遠景です。夕景47と52では手前に重なる高架とマスを隠しています。

## 道と街

v3.2 の28地域、中央広場と8人分の開始位置、道路578本、隣接関係1,415組、全1,200マスの平面位置を引き継ぎました。外縁などの短い接続37区間のうち26区間が2歩、11区間が3歩です。人里は街路に沿う町家、畜生界と外の世界は高層街、旧都は旅館街、月の都は白壁と青緑の屋根で区別しています。街区の大きさは道路から決め、拠点や店の敷地と重なる部分を除いて建物を配置しました。

| マス | 数 | 表示 |
| --- | ---: | --- |
| 出発点 | 1 | 龍神像のある中央広場 |
| 物件 | 39 | 黄色の四角 |
| イベント | 140 | 朱の菱形。うち13拠点は深紅の八角形 |
| 無印 | 1,020 | 青緑の丸。何も起きません。データの gain は互換用の識別子です |

地名帳の265項目は、マスに直接対応する180地点と、同じ入口で案内する85件です。紅魔館の正門など独立した立ち寄り場所は残しました。館内・周辺の案内は別の停車マスを消費しません。既存のTHBWiki参照を引き継ぎ、補助資料を利用した7件は「参考資料」と表示します。

里を盆地に、地獄や旧地獄をさらに低い谷に置き、異界を高い段丘と稜線で囲みました。13拠点のマスから建物までの参道は景観の一部です。進める道はマスをつなぐ細い線で示しています。8基の鳥居は駒の通り道にあります。OSの動きを減らす設定が有効な場合は駒を即座に移動します。

里の周囲に田畑116区画を配置し、うち15か所を3〜5段の棚田にしました。竹林は2,085本。街路沿いの家並みは人里151、旧都208、畜生界97、外の世界195、月の都191の配置単位から成ります。個別の寺社や店舗は含みません。

地名帳の全項目に別々の建物があるわけではありません。専用の注視位置をもつマスは104か所です。意匠の手がかりと創作した部分の区別は [考証メモ](docs/考証.md) にまとめました。

## ファイル

- Gensokyo.blend は編集用シーンです。13拠点が個別オブジェクトになっています。08はポーン、09は経路と開始位置の確認用です。どちらも初期非表示です。17台のカメラと map.json が入っています。
- data/Gensokyo.glb、data/Piece.glb、data/map.json はゲーム組み込み用です。GLB と JSON の座標系は東が +X、上が +Y、南が +Z。Blender 内では東が +X、北が +Y、上が +Z です。links は nodes の配列添字、inside は同じ入口の案内、model と anchor は視点を合わせる位置と半径です。
- data/地点台帳.csv は案内と停車先、出典、参照先をまとめた表です。
- preview/Atlas.png は地名入り 7,200 × 5,040、Overview.png は縮小版です。Evening は夕景62点、Hubs は各拠点の近景、World、Heart、Village は Blender のレンダーです。
- docs/verification.json に検査結果があります。74度の移動視点では全方向のマス中心と8つの開始位置を検査しました。中央広場の中心には龍神像があります。低い鑑賞視点では手前の建物でマスが隠れます。上から見るには傾きボタンを使えます。

検証には PC の Chrome を使用し、縦横のモバイル相当サイズでも画面と操作をテストしています。スマホ実機の性能は未計測です。車、湯気、水、舞台照明は静止した立体表現です。

## 再生成

Windows、Python 3.12、Node.js、Chrome、Blender 5.3 を使用。以下は展開したフォルダー内で実行します。既に依存関係が用意されている作業環境ではインストールを省略してください。

```powershell
python -m venv .work/venv
$env:PATH = (Resolve-Path .work/venv/Scripts).Path + ';' + $env:PATH
$env:PYTHONUTF8 = '1'
python -m pip install -r requirements.txt
npm install --prefix .work --no-save three@0.180.0 esbuild@0.25.10 gltf-validator@2.0.0-dev.3.10
python src/proto_build.py
python src/pack.py
python src/tours.py
python src/check_ui.py
python src/check_motion.py
python src/plate.py --quick
python src/plate.py
python src/pack.py draft
python src/survey.py
node src/validate.cjs
node src/path_qa.mjs
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P src/make_blend.py
& $blender -b --factory-startup Gensokyo.blend --python-exit-code 1 -P src/photos.py -- World Heart Village
python src/audit.py
python src/archive.py
```

src/lands.txt、roads.txt、sites.txt が元の地形・道・地点定義です。inputs/roads_v32.json は固定した道路網との照合用です。inputs/catalog.json と src/guide.py が案内の本文と割り当て、src/architecture.py、places.py、districts.py、palaces.py、estates.py が建物と敷地、approaches.py が参道と鳥居、ranges.py が外周の山並み、city.py が街区、terrain.py、waterways.py、groves.py、outings.py が周辺の景観を担当します。入力として同梱した data/Piece.glb を保持してください。元の試作フォルダーへの依存はありません。
