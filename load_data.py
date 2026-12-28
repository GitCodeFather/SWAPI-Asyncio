import asyncio
import aiohttp
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from models import SwapiPeople
from migrate import DSN
from sqlalchemy import delete


BASE_URL = "https://swapi-node.vercel.app"


async def fetch_page(session, page):
    url = f"{BASE_URL}/api/people?page={page}&limit=10"
    async with session.get(url) as response:
        response.raise_for_status()
        return await response.json()


async def fetch_field(session, path, field):
    url = f"{BASE_URL}{path}"
    async with session.get(url) as response:
        response.raise_for_status()
        data = await response.json()
        return data["fields"][field]


async def fetch_joined(session, paths, field):
    tasks = [fetch_field(session, path, field) for path in paths]
    values = await asyncio.gather(*tasks)
    return ", ".join(values)


async def resolve_person(session, person):
    person_id = person["url"].split("/")[-1]
    homeworld, films, starships, vehicles = await asyncio.gather(
        fetch_field(session, person["homeworld"], "name"),
        fetch_joined(session, person["films"], "title"),
        fetch_joined(session, person["starships"], "starship_class"),
        fetch_joined(session, person["vehicles"], "name")
    )
    return {
        "id": person_id,
        "birth_year": person.get("birth_year", ""),
        "eye_color": person.get("eye_color", ""),
        "films": films,
        "gender": person.get("gender", ""),
        "hair_color": person.get("hair_color", ""),
        "height": person.get("height", ""),
        "homeworld": homeworld,
        "mass": person.get("mass", ""),
        "name": person.get("name", ""),
        "skin_color": person.get("skin_color", ""),
        "starships": starships,
        "vehicles": vehicles,
    }


async def fetch_all_people(session):
    tasks = [fetch_page(session, page) for page in range(1, 10)]
    pages = await asyncio.gather(*tasks)

    people = []
    for page in pages:
        for item in page["results"]:
            people.append(item["fields"])
    return people


async def save_people(records):
    engine = create_async_engine(DSN)
    Session = async_sessionmaker(engine)

    async with Session() as session:
        await session.execute(delete(SwapiPeople))
        session.add_all([SwapiPeople(**record) for record in records])
        await session.commit()
    await engine.dispose()


async def main():
    async with aiohttp.ClientSession() as session:
        people = await fetch_all_people(session)
        print(len(people))

        tasks = [resolve_person(session, person) for person in people]
        records = await asyncio.gather(*tasks)
        await save_people(records)


if __name__ == '__main__':
    asyncio.run(main())
