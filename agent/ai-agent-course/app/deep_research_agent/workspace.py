from pathlib import Path


class DeepResearchWorkspace:
    """
    项目四教学版 Workspace。

    目标：
    1. Sub-Agent 的长输出写入 workspace 文件，避免污染主上下文。
    2. messages 中只保留摘要和文件指针。
    3. 支持写入、读取、列举和清空。
    """

    def __init__(
        self,
        root_dir: str = "data/deep_research_workspace",
    ):
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def write_file(
        self,
        file_path: str,
        content: str,
    ) -> str:
        path = self.root_dir / file_path.lstrip("/")
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_text(
            content,
            encoding="utf-8",
        )
        return str(path)

    def read_file(
        self,
        file_path: str,
    ) -> str:
        path = self.root_dir / file_path.lstrip("/")

        if not path.exists():
            raise FileNotFoundError(
                f"文件不存在：{path}"
            )

        return path.read_text(
            encoding="utf-8",
        )

    def list_files(self) -> list[str]:
        return sorted(
            "/" + str(path.relative_to(self.root_dir)).replace("\\", "/")
            for path in self.root_dir.rglob("*")
            if path.is_file()
        )

    def clear(self) -> None:
        for path in self.root_dir.rglob("*"):
            if path.is_file():
                path.unlink()
