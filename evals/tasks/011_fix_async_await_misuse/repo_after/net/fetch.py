"""Bounded concurrent fetching."""
import asyncio


async def _bounded(semaphore, fetch, url):
    async with semaphore:
        return await fetch(url)


async def fetch_all(fetch, urls, limit=5):
    """Fetch every url with at most limit requests in flight."""
    semaphore = asyncio.Semaphore(limit)
    return list(await asyncio.gather(*(_bounded(semaphore, fetch, u) for u in urls)))


async def total_size(fetch, urls):
    return sum(len(body) for body in await fetch_all(fetch, urls))
