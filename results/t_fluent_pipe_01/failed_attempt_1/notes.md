# Fluent 점검: 원관 층류 (축대칭) vs Hagen-Poiseuille

- 원관 반지름 1.0 mm, 길이 60.0 mm, 격자 120 x 20, 밀도 860.0 kg/m³, 점도 0.03 Pa·s, 평균 속도 1.0 m/s
- 압력 강하는 x = 18.0 mm, 54.0 mm 단면 평균 압력 차. 이론 dp = 8 μ U Δx / R², 중심 속도 2U
- 실패: Fluent run failed: RuntimeError('values did not change between chunks: iterate probably failed silently')
