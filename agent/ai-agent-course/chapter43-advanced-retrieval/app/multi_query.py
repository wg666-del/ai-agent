from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

import os
from dotenv import load_dotenv

load_dotenv()


llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
    temperature=0,
)


rewrite_prompt = ChatPromptTemplate.from_template(
  """
你是一名企业知识库检索专家。

请将用户问题改写为适合企业知识库检索的查询。

要求：
1. 保留原始问题的核心意图。
2. 补充必要的专业关键词。
3. 去除模糊表达。
4. 不要回答问题。
5. 只输出改写后的查询。

用户问题：
{question}
"""
)


rewrite_chain = rewrite_prompt | llm


def rewrite_query(question: str) -> str:
    result = rewrite_chain.invoke(
        {
            "question": question,
        }
    )

    return result.content


if __name__ == "__main__":
    result = rewrite_query(
        "之前那个东西为什么不能用了？"
    )

    print(result)