import asyncio
from MagicbricksScrapper import scrapper


def main():
    asyncio.run(
        scrapper.scrap(
            cityName="Mumbai",
            bedroom=(2, 3),
            proptype=("Multistorey-Apartment", "Villa"),
        )
    )


if __name__ == "__main__":
    status = main()
    exit(status)
