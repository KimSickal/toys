# kimsickal/toys

단일 HTML 파일로 만든 작은 게임과 도구 모음. GitHub Pages로 서빙한다.
토이 파일은 레포 루트에 두고, `https://kimsickal.github.io/toys/<이름>.html`로 열린다.

https://kimsickal.github.io/toys/

## 새 토이 추가하기 (toy 브랜치)

1. main에서 `toy/<이름>` 브랜치를 딴다.
2. 루트에 `<이름>.html`을 만들고 `<head>`에 메타데이터를 적는다.
3. 푸시하면 GitHub Actions가 바뀐 루트의 `*.html`(`index.html` 제외)을 main에 복사하고 `toys.json`을 갱신한다.

```bash
git switch -c toy/my-tool main
# my-tool.html 작성
git add my-tool.html && git commit -m "my-tool" && git push -u origin toy/my-tool
```

```html
<title>내 도구</title>
<meta name="description" content="한 줄 설명">
<meta name="toy:emoji" content="🛠️">
<meta name="toy:tags" content="tool, util">
```

- `<title>`이 없으면 파일 이름을 제목으로 쓴다. 나머지 메타는 선택.
- 이미 있는 항목이면 HTML에 적힌 값만 덮어쓰고, `added` 날짜는 처음 추가된 날로 유지한다.
- 브랜치는 반드시 main에서 따야 한다. 워크플로 파일이 브랜치에 있어야 Actions가 돈다.
- 브랜치에서 지운 파일이나 `toys.json` 수정은 main에 반영하지 않는다.

## 직접 추가하기

1. 루트에 HTML 파일 하나를 넣는다. (예: `my-tool.html`)
2. `toys.json`에 항목을 추가한다.

```json
{
  "file": "my-tool.html",
  "title": "내 도구",
  "emoji": "🛠️",
  "description": "한 줄 설명",
  "tags": ["tool"],
  "added": "2026-12-07"
}
```

- `file`, `title`만 필수. 나머지는 선택.
- 목록은 `added` 최신순으로 정렬되고, `tags`는 상단 필터 칩으로 나온다.
- 토이 안에서 목록으로 돌아가는 링크는 `./`로 걸면 된다.

## 로컬에서 보기

`index.html`이 `toys.json`을 fetch하므로 파일을 직접 열지 말고 간단한 서버로 띄운다.

```bash
python3 -m http.server 8000
```
