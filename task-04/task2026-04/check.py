import json
from collections import Counter
from pathlib import Path
from time import perf_counter
from solution import Solution


def b3_score(expected, predicted):
    n = len(expected)
    if n == 0:
        return 0.0, 0.0, 0.0
    true_sizes = Counter(expected)
    pred_sizes = Counter(predicted)
    intersections = Counter(zip(expected, predicted))
    precision = sum(size ** 2 / pred_sizes[s] for (k, s), size in intersections.items()) / n
    recall = sum(size ** 2 / true_sizes[k] for (k, s), size in intersections.items()) / n
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    return precision, recall, f1


def check(data, threshold=0.2):
    solution = Solution()
    solution.threshold = threshold
    start = perf_counter()
    expected = [label for text, label in data]
    predicted = [solution.predict(text) for text, label in data]
    precision, recall, f1 = b3_score(expected, predicted)
    print(f'Текстов: {len(data)}, групп: {len(set(predicted))}')
    print(f'P = {precision:.4f}, R = {recall:.4f}, B3 F1 = {f1:.4f}')
    print(f'Время: {perf_counter() - start:.2f} с')
    return precision, recall, f1


if __name__ == '__main__':
    path = Path(__file__).parent / 'dev-dataset-task2026-04.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    check(data)
