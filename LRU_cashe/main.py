import time
import random
from collections import OrderedDict

# ==========================================
# 1. Клас LRUCache для збереження результатів
# ==========================================
class LRUCache:
    def __init__(self, capacity: int = 1000):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return -1
        # Переміщуємо елемент в кінець, позначаючи його як "найсвіжіший"
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            # Видаляємо перший (найдавніший) елемент
            self.cache.popitem(last=False)

    def invalidate_index(self, index: int):
        """
        Видаляє з кешу всі діапазони (ключі виду (left, right)),
        які містять змінений index.
        """
        # Створюємо список ключів для видалення під час ітерації
        keys_to_remove = [
            key for key in self.cache.keys() if key[0] <= index <= key[1]
        ]
        for key in keys_to_remove:
            del self.cache[key]


# ==========================================
# 2. Функції без використання кешування
# ==========================================
def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])

def update_no_cache(array, index, value):
    array[index] = value


# ==========================================
# 3. Функції з використанням кешування
# ==========================================
# Ініціалізуємо глобальний об'єкт кешу
cache_store = LRUCache(capacity=1000)

def range_sum_with_cache(array, left, right):
    key = (left, right)
    cached_res = cache_store.get(key)
    
    if cached_res != -1:
        return cached_res
    
    # Cache-miss: обчислюємо та зберігаємо
    result = sum(array[left:right + 1])
    cache_store.put(key, result)
    return result

def update_with_cache(array, index, value):
    # Оновлюємо значення в масиві
    array[index] = value
    # Інвалідуємо (очищуємо) зачеплені діапазони в кеші
    cache_store.invalidate_index(index)


# ==========================================
# 4. Функція генерації запитів (з умови)
# ==========================================
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


# ==========================================
# 5. Головний блок тестування продуктивності
# ==========================================
if __name__ == "__main__":
    # Константи для тестування
    N = 100_000
    Q = 50_000
    
    # Генерація початкових даних (числа від 1 до 100)
    original_array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)
    
    print(f"Запуск тесту для N = {N}, Q = {Q} запитів...")
    print("-" * 50)

    # Тест 1: Без кешування
    # Робимо копію масиву, щоб обидва тести працювали з ідентичними даними
    array_no_cache = original_array.copy()
    
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            _, L, R = query
            range_sum_no_cache(array_no_cache, L, R)
        elif query[0] == "Update":
            _, idx, val = query
            update_no_cache(array_no_cache, idx, val)
    end_time = time.time()
    time_no_cache = end_time - start_time

    # Тест 2: З LRU-кешем
    array_with_cache = original_array.copy()
    
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            _, L, R = query
            range_sum_with_cache(array_with_cache, L, R)
        elif query[0] == "Update":
            _, idx, val = query
            update_with_cache(array_with_cache, idx, val)
    end_time = time.time()
    time_with_cache = end_time - start_time

    # Виведення результатів
    print(f"Час виконання без кешування: {time_no_cache:.2f} сек")
    print(f"Час виконання з LRU-кешем:   {time_with_cache:.2f} сек")
    
    if time_with_cache > 0:
        speedup = time_no_cache / time_with_cache
        print(f"Прискорення:                x{speedup:.2f}")
    print("-" * 50)