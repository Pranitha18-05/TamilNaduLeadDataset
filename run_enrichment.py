from app.enrichment.enhance_dataset import DatasetEnricher

def main():

    enricher = DatasetEnricher(

        "output/advanced_lead_scoring.xlsx"

    )

    enricher.run()


if __name__ == "__main__":

    main()