# Mini Git · codyssey5-2

Python 3.10 이상에서 표준 라이브러리만 사용합니다. 명령 한 줄마다 커밋 그래프를 갱신하거나 조회합니다. 실제 파일은 추적하지 않으며 종료 시 메모리의 이력은 사라집니다.

## 항목 1 · VS Code 실행 결과

**[스크린샷 7장과 해설 한 번에 보기](docs/evidence.md)** · [캡처에 사용한 명령어](docs/demo.txt) · [자동 테스트](test_mini_git.py)

아래 표에서 **원본**을 누르면 해당 평가 화면만 크게 볼 수 있습니다. 같은 세션에서 촬영했으며 06번은 검색과 정렬을 두 화면으로 나눴습니다.

|번호|확인할 기능|화면에서 확인할 결과|스크린샷|
|---|---|---|---|
|01|초기화 · `INIT`|현재 브랜치 `main`, 사용자 `Alice Kim`|[원본 01](docs/screenshots/01-INIT.jpg)|
|02|브랜치 생성·전환 · `BRANCH`, `SWITCH`, `COMMIT`|`feature`에 000002·000003, `main`에 000004 생성|[원본 02](docs/screenshots/02-BRANCH.jpg)|
|03|부모 우선 출력 · `LOG`|000001 → 000002 → 000004 → 000003 순서|[원본 03](docs/screenshots/03-LOG.jpg)|
|04|최단 경로 · `PATH`|두 브랜치 사이 3칸 이동, 독립된 이력에는 `No path`|[원본 04](docs/screenshots/04-PATH.jpg)|
|05|전체 조상 · `ANCESTORS`|000003의 조상은 000002와 000001, 루트는 `No commits`|[원본 05](docs/screenshots/05-ANCESTORS.jpg)|
|06|검색·정렬 · `SEARCH`, `LOG --sort-by`|login 2건, Alice Kim 5건, Bob 0건, 날짜순·작성자순 각 5건|[원본 06 검색](docs/screenshots/06a-SEARCH.jpg) · [원본 06 정렬](docs/screenshots/06b-SORT.jpg)|

캡처에서는 작성자가 한 명입니다. 서로 다른 이름의 정렬 순서는 [두 작성자를 사용하는 테스트](test_mini_git.py#L44)에서 확인할 수 있습니다.

## 실행 방법

~~~sh
python main.py
python -m unittest -v
~~~

스크린샷과 같은 순서로 실행하려면 PowerShell에서 `Get-Content docs/demo.txt | python main.py`, Bash에서는 `python main.py < docs/demo.txt`를 사용하세요. 입력을 파일로 전달하면 명령어 자체는 화면에 표시되지 않을 수 있습니다.

아래 명령 표와 구조 그림은 [기본 시나리오](scenario.txt)를 기준으로 합니다. 캡처에서는 조상을 두 단계까지 확인하려고 `Fix login` 커밋을 추가해 이후 번호가 하나씩 커집니다.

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

## 커밋 이력에 DAG가 필요한 이유 (평가 12)

커밋은 자신이 어떤 기록에서 출발했는지 부모로 표시합니다. 이 관계를 따라 과거로 거슬러 올라갈 때 출발점으로 돌아오지 않는 구조를 **방향성 비순환 그래프(DAG)**라고 합니다.

예를 들어 B의 부모가 A이면 기본 LOG는 A를 먼저 출력해야 합니다. 나중에 A의 부모를 B로 바꾸면 B도 A보다 먼저 나와야 합니다. 두 조건을 동시에 만족할 수 없고, A가 자기 자신의 조상이 됩니다. 방문 기록으로 탐색의 무한 반복을 막아도 이 모순은 남습니다.

### 기존 이력을 바꾸지 않고 사이클을 막는 방법

1. **생성 시점** — [Repository.commit](repository.py#L75)은 새 커밋의 부모로 이미 존재하는 브랜치 끝 커밋만 선택합니다. 부모를 따라갈 때마다 더 일찍 생성된 커밋으로 이동하므로 출발점으로 돌아올 수 없습니다.
2. **생성 이후** — [Commit](repository.py#L9)은 `frozen=True`로 필드 재할당을 막고 부모 목록은 튜플로 보관합니다. 새 커밋을 만들면 브랜치가 가리키는 위치와 자식 목록은 갱신되지만, 기존 커밋의 부모는 그대로입니다. 따라서 같은 커밋에서 조회한 과거 이력이 유지됩니다.
3. **검증** — [topological](algorithms.py#L53)은 모든 부모가 출력된 커밋만 처리합니다. 사이클 때문에 대기열이 비었는데도 출력하지 못한 커밋이 남으면 `ValueError("Cycle detected")`를 발생시킵니다.

사이클이 없어도 B의 부모를 다른 과거 커밋으로 바꾸면 B의 이력은 달라집니다. **DAG는 부모 우선 순서를 보장할 수 있게 하고, 이력 불변성은 한 번 정한 부모 관계를 보존합니다.** 이 구현에서는 새 커밋을 추가할 때 두 조건을 함께 지킵니다.

## 커밋이 10배로 늘어나면 어디가 느려질까? (평가 17)

**이번 측정에서는 날짜순 정렬에 가장 많은 시간이 걸렸습니다.** 한편 `PATH`는 바로 옆 커밋을 찾는 데도 이력 전체의 크기에 영향을 받았습니다.

|측정한 작업|1,000개|10,000개|증가 배율|
|---|---:|---:|---:|
|기본 LOG 순서 계산|0.269 ms|3.496 ms|13.0배|
|LOG --sort-by=date 순서 계산|2.424 ms|38.828 ms|16.0배|
|PATH로 첫 번째와 두 번째 커밋 연결|0.354 ms|3.467 ms|9.8배|
|전체 커밋을 출력용 문자열로 변환|0.890 ms|9.973 ms|11.2배|

Windows, Python 3.13.2에서 한 브랜치에 같은 작성자와 메시지로 커밋을 이어 붙였습니다. 각 작업을 한 번 예열한 뒤 5회 평균을 7번 구해 중앙값을 기록했습니다. 커밋 생성과 터미널 표시 시간은 제외했습니다. 표의 배율은 이 환경에서 관찰한 값이며 입력 형태와 실행 환경에 따라 달라집니다.

### 병목과 개선 순서

1. **같은 정렬을 반복할 때** [Repository.log](repository.py#L90)는 요청할 때마다 전체 해시 목록을 다시 병합 정렬합니다. 계산량은 O(n log n)이므로 1천 개에서 1만 개로 늘면 이론상 약 13.3배입니다. 이력이 그대로라면 정렬 기준별로 결과 목록을 보관하고 새 커밋이 생길 때 비우는 방법이 있습니다. 정렬을 다시 하는 시간을 줄이는 대신 기준마다 O(n)의 메모리가 필요하고, 모든 행을 출력하는 비용은 남습니다.
2. **가까운 커밋을 찾을 때** [shortest_path](algorithms.py#L39)는 목적지에서 출발해 연결된 커밋 전체의 거리를 구합니다. 지금은 두 노드가 붙어 있어도 1만 개를 모두 방문합니다. PATH 전용으로 BFS에 종료 조건을 추가해 출발점의 거리가 확정되면 멈출 수 있습니다. 이때 더 짧은 거리의 노드는 이미 발견됐으므로 사전순으로 가장 작은 최단 경로를 복원할 수 있습니다. 경로가 없으면 최악 O(V+E)이고, 모든 조상이 필요한 ANCESTORS에는 조기 종료를 적용하지 않습니다.
3. **긴 로그를 출력할 때** [format_commits](main.py#L7)는 모든 행을 리스트에 담고 다시 큰 문자열로 합칩니다. 한 줄씩 생성해 일정 개수씩 출력하면 한꺼번에 보관하는 문자열이 줄어듭니다. 다만 전체 로그를 보여 주려면 모든 행을 한 번씩 처리해야 합니다.

### 역색인이 한 곳에 몰리면 어떻게 나눌까?

현재 [Index](repository.py#L19)는 작성자와 단어별 커밋 ID 목록을 한 프로세스의 메모리에 보관합니다. 커밋 수와 서로 다른 단어 수가 늘면 목록이 차지하는 공간도 커집니다. 한 서버의 메모리나 처리량이 한계에 가까워지면 역색인을 여러 저장소로 나누는 **인덱스 샤딩**을 검토할 수 있습니다.

|상황|분산 방법|주의할 점|
|---|---|---|
|검색이 여러 단어에 고르게 분포함|`word:login`처럼 색인 종류와 검색어를 묶고, 고정된 해시 함수의 결과를 4로 나눈 나머지로 담당 샤드 0~3을 정합니다. 저장과 조회에 같은 규칙을 쓰면 단어 하나를 찾을 때 담당 샤드만 조회합니다.|여러 단어를 AND 검색할 때는 각 샤드에서 받은 ID 목록의 교집합을 구해야 합니다. 큰 목록을 전송하면 통신 비용이 커집니다.|
|특정 작성자나 단어에 기록이 집중됨|이 CLI는 작성자가 한 명이므로 이름만으로 나누면 모든 작성자 기록이 한 샤드에 쌓입니다. 이런 키는 커밋 생성 번호 구간별로 목록을 더 나눠 여러 샤드에 배치합니다.|한 작성자의 전체 이력을 찾을 때는 여러 구간을 읽고 생성 순서대로 합쳐야 합니다. 구간을 나눠도 전체 결과를 출력하는 비용은 남습니다.|

현재처럼 한 프로세스에서 딕셔너리만 네 개로 나누면 전체 메모리 사용량이 줄지 않습니다. 도입 여부는 같은 데이터로 **샤드별 최대 메모리 사용량, 검색 요청 분포, 응답 시간**을 비교해 판단합니다. 특히 한 명의 작성자에 요청이 몰리는 경우와 여러 단어에 고르게 분산되는 경우를 따로 측정해야 합니다.

위 개선안은 현재 동작을 분석한 설계 제안입니다. 적용한다면 같은 입력으로 다시 측정하고, 새 커밋 직후 로그가 갱신되는지와 최단 경로 동률 결과가 유지되는지도 확인합니다.

<details>
<summary>측정 재현용 Python 코드</summary>

저장소 루트에서 Python으로 실행합니다. 결과 단위는 호출당 밀리초입니다.

```python
from time import perf_counter
from algorithms import merge_sort
from main import format_commits
from repository import Repository

for n in (1000, 10000):
    repo = Repository("Alice")
    ids = [repo.commit("test") for _ in range(n)]
    tasks = {
        "LOG": lambda: repo.log(),
        "date": lambda: repo.log("date"),
        "PATH": lambda: repo.path(ids[0], ids[1]),
        "format": lambda: format_commits(repo, ids),
    }
    for name, task in tasks.items():
        task()
        samples = []
        for _ in range(7):
            start = perf_counter()
            for _ in range(5):
                task()
            samples.append((perf_counter() - start) * 1000 / 5)
        print(n, name, merge_sort(samples, lambda x: x)[3])
```

</details>

## 카운터와 난수는 테스트에 어떤 차이를 만들까? (평가 18)

**현재는 카운터를 사용합니다.** [커밋 생성 코드](repository.py#L75)는 1부터 차례로 번호를 붙여 최소 여섯 자리의 16진수로 표시합니다. 새 프로세스에서 같은 명령을 실행하면 같은 번호가 나와 [실습 시나리오](scenario.txt)의 PATH와 ANCESTORS 명령을 그대로 재사용할 수 있습니다. 같은 프로세스에서 INIT을 다시 해도 카운터는 이어집니다.

|비교 기준|카운터 방식|난수 방식으로 바꾼다면|
|---|---|---|
|재현성|같은 순서로 커밋을 만들면 같은 ID가 나옵니다. 시각은 달라집니다.|실행마다 ID가 달라질 수 있습니다. 테스트용 생성기에 같은 시드 또는 정해진 번호 목록을 넣어 재현합니다.|
|중복 방지|번호를 잘라내거나 되돌리지 않으므로 세션 안에서 고유합니다.|이미 발급한 ID를 집합에 기록하고 중복이면 다시 뽑습니다. INIT 이후에도 이 집합을 유지해야 이전 ID를 재사용하지 않습니다.|
|디버깅|번호로 생성 순서를 추적하기 쉽습니다.|번호만으로 순서를 알 수 없어 입력 명령과 실제 발급 ID를 함께 기록합니다.|

예를 들어 [test_demo](test_mini_git.py#L76)는 `000002->000001->000003`을 기대합니다. 난수로 바꾸면 시나리오가 참조하는 고정 번호부터 존재하지 않을 수 있습니다. 이때 올바른 경로 탐색도 테스트에서는 실패합니다.

### 생성 방식을 바꾼다면 확인할 테스트

- **기능 테스트**는 실제로 반환된 ID를 사용합니다. 아래처럼 하면 두 방식 모두에서 브랜치 사이의 경로를 검증할 수 있습니다.

  ```python
  from repository import Repository

  repo = Repository("Alice")
  root = repo.commit("Start")
  repo.branch("feature")
  repo.switch("feature")
  feature = repo.commit("Login")
  repo.switch("main")
  main = repo.commit("Payment")
  assert repo.path(feature, main) == [feature, root, main]
  ```

- **발급 규칙 테스트**는 방식별로 분리합니다. 현재 [test_reset](test_mini_git.py#L30)은 재초기화 후 다음 번호가 `000002`인지 검사합니다. 난수 방식에서는 후보를 `aaaaaa → aaaaaa → bbbbbb`로 고정하고 첫 커밋 후 INIT을 실행합니다. 두 번째 커밋이 중복 후보를 건너뛰고 `bbbbbb`를 받는지 확인합니다.
- **경로 동률 테스트**에서는 ID가 달라지면 사전순으로 앞서는 경로도 달라질 수 있습니다. [test_diamond](test_mini_git.py#L54)처럼 노드 이름을 고정하면 난수와 관계없이 동률 처리 규칙만 검증할 수 있습니다.
