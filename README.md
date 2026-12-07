# toys

단일 HTML 파일로 만든 작은 게임과 도구 모음. GitHub Pages로 서빙한다.

https://kimsickal.github.io/toys/

## 새 토이 추가하기

1. `toys/` 폴더에 HTML 파일 하나를 넣는다. (예: `toys/my-tool.html`)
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
- 토이 안에서 목록으로 돌아가는 링크는 `../`로 걸면 된다.

## 로컬에서 보기

`index.html`이 `toys.json`을 fetch하므로 파일을 직접 열지 말고 간단한 서버로 띄운다.

```bash
python3 -m http.server 8000
```
