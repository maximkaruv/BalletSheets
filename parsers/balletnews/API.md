# Создание RSS API для balletnews.co.uk

1. Получеаем карточки постов
   `rss > channel > item[]`

2. Проверяем удовлетворительная ли дата `pubDate`

3. Получаем метаданные
   `pubDate`
   `title`
   `link`
   `dc:creator`
   `description`

4. Переходим по `link`
   - Получаем HTML страницы
   - Извлекаем `div.post-thumbnail.header > img` >> `src`
