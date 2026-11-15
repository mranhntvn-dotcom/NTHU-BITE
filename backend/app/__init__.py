import typing
import sqlalchemy.util.typing as _st

# Python 3.14 compatibility: SQLAlchemy 2.0.40 Union.__getitem__(types) fix
_st.make_union_type = lambda *types: typing.Union[types]
