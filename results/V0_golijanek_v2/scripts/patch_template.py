"""Text fixes after the transient and grid results (oscillation is numerical, not shown to be physical)."""
import os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = os.path.join(W, "07_report", "template.html")
t = open(f, encoding="utf-8").read()
R = [
    ("판 뒤 전단층이 말려 소용돌이를 만드는 실제 불안정성 때문이며, 평균값을 썼습니다.</li>",
     "같은 점을 시간에 따라 푼 계산(Δt 2 ms)은 진동 없이 한 값으로 안정됐고, 그 값이 정상 계산의 평균과 0.01 % 안에서 같습니다. 그래서 진동은 정상 해법이 한 해에 정착하지 못하고 맴도는 수치 현상으로 보고 평균값을 썼습니다.</li>"),
    ("판 뒤 전단층이 말려 소용돌이가 생기는 실제 불안정성을 정상상태 해법이 진동으로 나타낸 것입니다(6장 그림).",
     "판 뒤 긴 재순환 영역과 전단층에서 SIMPLE 반복이 한 해에 정착하지 못하고 맴도는 것입니다(6장 S1_9 그림의 소용돌이가 그 순간 모습). 7장의 시간 정확 계산에서는 같은 점이 진동 없이 한 값으로 안정됐습니다."),
    ("판 뒤 전단층이 말려 x ≈ 95 mm 에 소용돌이가 생겼습니다. 정상 계산이 진동하는 원인입니다.",
     "정상 계산 마지막 반복의 순간 모습입니다. 반복이 맴도는 동안 판 뒤 전단층에 소용돌이(x ≈ 95 mm)가 생겼다 사라집니다. 시간 정확 계산(7장)에서는 이 소용돌이가 남지 않습니다."),
    ("<li>Re ≈ 500 이상은 정상 계산의 평균값입니다. 한 점은 비정상 계산과 비교했지만 모든 점을 비정상으로 풀지는 않았습니다.</li>",
     "<li>Re ≈ 500 이상은 정상 계산의 평균값입니다. Re 921 한 점만 비정상 계산과 비교했습니다. Δt 2 ms 는 작은 흔들림을 누를 수 있어서, 실제 유동이 미세하게 흔들리는지는 더 작은 Δt 로 확인해야 합니다.</li>"),
    ("<li><b>격자와 출구 길이 탓은 아닙니다.</b> 격자 불확도는 {{GRID_UNC}}, 출구를 50D 로 늘린 차이는 0.02 % 입니다(7장).",
     "<li><b>격자와 출구 길이 탓은 아닙니다.</b> 격자 불확도는 {{GRID_UNC}}, 출구를 50D 로 늘린 차이는 0.02 % 입니다(7장). Re 921 에서 격자를 촘촘히 하면 Δp 가 더 낮아져(C 가 더 커져) 차이가 오히려 벌어지는 방향입니다."),
    ("<li>Workbench Design Points 연동이",
     "<li>Re 921 의 격자 불확도(±1.2 %)는 Re 372(±0.1 %)보다 큽니다. 고Re 점의 C 는 격자에 따라 0.5–1 % 정도 더 커질 수 있습니다.</li>\n    <li>Workbench Design Points 연동이"),
]
for a, b in R:
    if a not in t:
        print("NOT FOUND:", a[:60])
    t = t.replace(a, b)
open(f, "w", encoding="utf-8").write(t)
print("patched")
