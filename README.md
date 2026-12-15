# Mini Git · codyssey5-2

Python 3.10 이상에서 표준 라이브러리만 사용합니다. 명령 한 줄마다 커밋 그래프를 갱신하거나 조회합니다. 실제 파일은 추적하지 않으며 종료 시 메모리의 이력은 사라집니다.

~~~sh
python main.py
python -m unittest -v
~~~

[전체 시나리오](scenario.txt)를 새 프로세스에서 실행하려면 PowerShell에서 `Get-Content scenario.txt | python main.py`, Bash에서는 `python main.py < scenario.txt`를 사용하세요.

## 명령과 예시

명령 이름은 대소문자를 구분하지 않습니다. 공백이 포함된 인자는 따옴표로 감쌉니다. 옵션은 소문자로 씁니다. 아래 결과는 시나리오 중 일부이며 목록은 해시만 요약했습니다.

|문법|예시|결과|
|---|---|---|
|INIT 사용자|init "Alice Kim"|main, Alice Kim|
|BRANCH 이름|branch feature|Created branch: feature|
|SWITCH 이름|switch feature|Switched to branch: feature|
|COMMIT 메시지|commit "Add login login"|[feature 000002] Add login login|
|LOG|log|000001, 000002, 000003|
|PATH 시작 끝|path 000002 000003|000002->000001->000003|
|ANCESTORS 해시|ancestors 000002|000001|
|SEARCH 검색어|search "add LOGIN"|000002|
|SEARCH --author=이름|search --author="Alice Kim"|000001, 000002, 000003|
|LOG --sort-by=기준|log --sort-by=date 또는 log --sort-by=author|000001, 000002, 000003|
|exit 또는 quit|quit|Bye.|

목록은 해시, 작성자, 시간대 포함 ISO 시각, 메시지 순입니다. 빈 목록은 `No commits`, 서로 끊어진 두 커밋은 `No path`입니다. 초기화 전에는 `Run INIT first`, 잘못된 입력은 `Invalid args`, 없는 대상은 `Unknown branch: bad` 또는 `Unknown commit: bad`, 중복 생성은 `Branch already exists: main`으로 표시합니다.

## 구조와 선택

~~~text
Session → Repository (user = Alice Kim)
          HEAD → main → 000003 ─┐
              feature → 000002 ─┴→ 000001
                empty → 000004     (첫 커밋 전에 분기한 독립 이력)
          commits[hash] → Commit(hash, message, author, timestamp, parents)
          children[000001] → [000002, 000003]
          index.words[login] → [000002]
          index.authors[Alice Kim] → [000001, 000002, 000003, 000004]
~~~

그림은 마지막 커밋 뒤에 다시 `switch main`을 실행한 상태입니다.

|결정|이유 및 비용|
|---|---|
|INIT 재실행|이력과 색인은 비우고 세션 카운터는 유지해 해시 재사용을 막습니다. 1부터 최소 6자리 16진수로 표현하며 잘라내지 않습니다.|
|첫 커밋 전 BRANCH|빈 위치도 복사해 별개의 루트를 만들 수 있습니다. 생성만으로 HEAD가 이동하지 않습니다.|
|기본 LOG|모든 브랜치의 이력을 한 번씩 출력합니다. Kahn 위상 정렬 O(V+E). 루트와 자식은 등록 순서대로 대기열에 들어갑니다.|
|옵션 LOG|날짜 또는 작성자 오름차순, 동률은 생성 순서입니다. 직접 구현한 안정 병합 정렬로 평균·최악 O(V log V), 보조 공간 O(V)입니다. 부모 우선 제약은 기본 LOG에 적용합니다.|
|PATH|목적지에서 무방향 BFS 후 남은 거리가 1 작은 후보 중 최소 해시를 택합니다. 첫 차이가 전체 문자열의 사전순을 결정합니다. O(V+E).|
|ANCESTORS|부모 방향 BFS로 방문한 해시를 한 번씩 출력하며 자신을 뺍니다. 최악 O(V+E).|
|SEARCH|공백 분리, 소문자 변환, 구두점 유지, 단어 전체 일치입니다. 여러 단어는 AND로 처리합니다. 작성자와 브랜치는 대소문자를 구분합니다. 단일 키 평균 O(1+k), 여러 키는 각 후보 목록 생성 및 교집합 비용이 듭니다.|

V는 커밋 수, E는 부모 연결 수, k는 결과 수입니다. 키 비교는 상수 시간으로 가정했습니다. 한 저장소의 CLI 작성자는 한 명이어서 작성자 순서 변경은 테스트 데이터로 확인합니다.

[명령 처리](main.py) · [저장소와 역색인](repository.py) · [탐색과 정렬](algorithms.py) · [테스트](test_mini_git.py)

금지 API 확인용 PowerShell 명령입니다. 결과는 0줄입니다.

~~~powershell
Select-String -Path *.py -Pattern '\bsorted\s*\(|\.sort\s*\('
~~~
