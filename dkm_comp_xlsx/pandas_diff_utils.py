from dataclasses import dataclass

import pandas as pd

@dataclass
class PrepareColumnsRet:
    added_cols = list
    removed_cols = list
    common_cols = set



def prepare_columns(df1:pd.DataFrame, df2: pd.DataFrame)->PrepareColumnsRet:
    # 1) Spalten-Diffs
    cols1, cols2 = set(df1.columns), set(df2.columns)
    added_cols = sorted(cols2 - cols1)
    removed_cols = sorted(cols1 - cols2)
    common_cols = sorted(cols1 & cols2)
    return PrepareColumnsRet(
        added_cols, removed_cols, common_cols
    )


def add_missing_rows_in_df2(df1:pd.DataFrame, df2:pd.DataFrame)->pd.DataFrame:
    # 2) Zeilen-Diffs (über Index)
    #idx1, idx2 = set(df1.index), set(df2.index)
    #added_rows = sorted(idx2 - idx1)
    #removed_rows = sorted(idx1 - idx2)
    #common_rows = sorted(idx1 & idx2)
    return df2.reindex(index=df1.index)