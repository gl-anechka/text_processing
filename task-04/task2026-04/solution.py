import re
import math
from collections import Counter

from nltk.stem.snowball import RussianStemmer
from nltk.corpus import stopwords

class Solution:
    def __init__(self):
        self.stemmer = RussianStemmer()
        self.stop_words = {word.replace('ё', 'е') for word in stopwords.words('russian')}
        self.N = 0  # кол-во уже обработанных документов
        self.df = Counter()  # кол-во документов, в которых встретился термин
        self.clusters = []  # список кластеров
        self.threshold = 0.2  # порог сходства документа с кластером

    # предобработка текста
    def preprocessing(self, text):
        text = text.lower().replace('ё', 'е')
        text = re.sub(r'https?://\S+|www\.\S+', ' ', text)  # удалили ссылки
        words = re.findall(r'[а-яa-z0-9]+', text)
        words = [self.stemmer.stem(word) for word in words if word not in self.stop_words]
        return words

    # формирование bag-of-words
    def get_counts(self, text):
        words = self.preprocessing(text)
        return Counter(words)  # количество вхождений каждого термина в документ

    # обновление статистики при обработке очередного документа
    def update_statistics(self, counts):
        self.N += 1
        self.df.update(counts.keys())

    # вычисление нормы вектора
    def get_norm(self, vector):
        return math.sqrt(sum(weight ** 2 for weight in vector.values()))

    # построение нормализованного вектора tf-idf
    def vectorize(self, counts):
        vector = {}
        for word, count in counts.items():
            idf = 1 + math.log(self.N / self.df[word])
            vector[word] = math.sqrt(count) * idf
        # нормализация вектора
        norm = self.get_norm(vector)
        if norm != 0:
            vector = {word: weight / norm for word, weight in vector.items()}
        return vector

    # скалярное произведение векторов
    def scalar_prod(self, a, b):
        result = 0.0
        for word, weight in a.items():
            result += weight * b.get(word, 0.0)
        return result

    # косинусное сходство документа с кластером
    def similarity(self, vector, cluster):
        norm = self.get_norm(cluster)
        if norm == 0:
            return 0.0
        return self.scalar_prod(vector, cluster) / norm

    # обновление вектора кластера
    def update_cluster(self, cluster, vector):
        for word, weight in vector.items():
            cluster[word] = cluster.get(word, 0.0) + weight

    # поиск подходящего кластера
    def find_cluster(self, vector):
        best_cluster = None
        best_similarity = self.threshold

        for i, cluster in enumerate(self.clusters):
            similarity = self.similarity(vector, cluster)
            if similarity > best_similarity:
                best_similarity = similarity
                best_cluster = i
        return best_cluster

    # создание нового кластера
    def create_cluster(self, vector):
        cluster_id = len(self.clusters)
        self.clusters.append(vector.copy())
        return cluster_id

    def predict(self, text: str) -> str:
        counts = self.get_counts(text)
        self.update_statistics(counts)
        vector = self.vectorize(counts)

        cluster_id = self.find_cluster(vector)
        if cluster_id is None:
            cluster_id = self.create_cluster(vector)
        else:
            self.update_cluster(self.clusters[cluster_id], vector)

        return str(cluster_id)