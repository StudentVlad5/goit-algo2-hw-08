import random
from typing import Dict
import time
from collections import deque


class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        # Хранилище історій повідомлень: {user_id: deque([timestamps])}
        self.user_history: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """
        Видаляє застарілі запити з вікна користувача.
        Якщо черга стає порожньою, запис про користувача видаляється взагалі.
        """
        if user_id in self.user_history:
            history = self.user_history[user_id]
            # Видаляємо всі мітки, які вийшли за межі поточного часового вікна
            while history and history[0] <= current_time - self.window_size:
                history.popleft()
            
            # Критерій 3: Якщо історія порожня, видаляємо користувача зі структури
            if not history:
                del self.user_history[user_id]

    def can_send_message(self, user_id: str) -> bool:
        """
        Перевіряє, чи може користувач відправити повідомлення в даний момент.
        """
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        # Критерій 2: При першому повідомленні (або якщо чергу очищено) завжди True
        if user_id not in self.user_history:
            return True
            
        # Критерій 1: Якщо кількість повідомлень у вікні перевищує ліміт — False
        return len(self.user_history[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        """
        Записує нове повідомлення (якщо це дозволено) й оновлює історію користувача.
        """
        current_time = time.time()
        
        if self.can_send_message(user_id):
            if user_id not in self.user_history:
                self.user_history[user_id] = deque()
            
            self.user_history[user_id].append(current_time)
            return True
            
        return False

    def time_until_next_allowed(self, user_id: str) -> float:
        """
        Розраховує час очікування в секундах до можливості відправлення наступного повідомлення.
        """
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        # Якщо відправка дозволена вже зараз, час очікування = 0.0
        if user_id not in self.user_history or len(self.user_history[user_id]) < self.max_requests:
            return 0.0
            
        # Оскільки max_requests = 1, найстаріше повідомлення, яке має "вийти" з вікна,
        # знаходиться на початку черги (індекс 0)
        oldest_msg_time = self.user_history[user_id][0]
        
        # Наступне повідомлення буде дозволено рівно через window_size секунд після найстарішого
        next_allowed_time = oldest_msg_time + self.window_size
        wait_time = next_allowed_time - current_time
        
        return max(0.0, wait_time)


# Демонстрація роботи
def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів (послідовні ID від 1 до 20)
    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        # Симулюємо різних користувачів (ID від 1 до 5)
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Невелика затримка між повідомленнями для реалістичності
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()