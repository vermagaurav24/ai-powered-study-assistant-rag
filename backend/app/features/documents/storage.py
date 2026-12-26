from pathlib import Path
from uuid import uuid4

class LocalFileStorage:

    def __init__(
        self,
        base_path: str = "storage",
    ):
        self.base_path = Path(base_path)

        self.base_path.mkdir(
            parents=True,
            exist_ok=True,
        )

    async def save(
        self,
        file_bytes: bytes,
        extension: str,
    ) -> str:

        filename = f"{uuid4()}{extension}"

        destination = self.base_path / filename

        destination.write_bytes(file_bytes)

        return filename

    def get_path(
        self,
        filename: str,
    ) -> Path:

        return self.base_path / filename

    async def delete(
        self,
        storage_key: str,
    ) -> None:

        path = self.base_path / storage_key

        if path.exists():
            path.unlink()



# from pathlib import Path
# from uuid import uuid4


# class LocalFileStorage:

#     def __init__(
#         self,
#         base_path: str = "storage",
#     ):
#         self.base_path = Path(base_path)

#         self.base_path.mkdir(
#             parents=True,
#             exist_ok=True,
#         )

#     async def save(
#         self,
#         file,
#         extension: str,
#     ) -> str:

#         filename = f"{uuid4()}{extension}"

#         destination = self.base_path / filename

#         with destination.open("wb") as output:
#             while chunk := await file.read(1024 * 1024):
#                 output.write(chunk)

#         return filename

#     def get_path(
#         self,
#         filename: str,
#     ) -> Path:

#         return self.base_path / filename

#     async def delete(
#         self,
#         storage_key: str,
#     ) -> None:

#         path = self.base_path / storage_key

#         if path.exists():
#             path.unlink()