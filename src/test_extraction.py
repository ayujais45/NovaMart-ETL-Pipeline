
from config_loader import load_config
from extraction.extract_data import extract_all_sources


def main():

    config = load_config()

    datasets = extract_all_sources(config)

    print("\nEXTRACTION SUMMARY")
    print("------------------")

    for name, dataframe in datasets.items():
        print(
            f"{name}: {len(dataframe)} rows, "
            f"{len(dataframe.columns)} columns"
        )


if __name__ == "__main__":
    main()
