from app.bot.topic import Category, Topic, answer, bilingual, block

TOOLS = (
    Topic(
        key="git",
        category=Category.TOOLS,
        titles=bilingual("git", "git"),
        keywords=(
            "git",
            "гит",
            "github",
            "гитхаб",
            "commit",
            "коммит",
            "branch",
            "ветка",
            "ветки",
        ),
        answers=answer(
            ru=block(
                "Git хранит историю изменений проекта, GitHub — хостинг для репозиториев.",
                "  git init                   создать репозиторий",
                "  git status                 что изменилось",
                "  git add .                  подготовить изменения",
                "  git commit -m \"Add chat\"   сохранить версию",
                "  git switch -c feature      новая ветка",
                "  git push / git pull        отправить и получить изменения",
                "Коммитьте часто и маленькими частями, сообщения пишите по смыслу. В .gitignore добавьте .env и .venv.",
            ),
            en=block(
                "Git keeps the change history of a project, GitHub hosts repositories.",
                "  git init                   create a repository",
                "  git status                 what changed",
                "  git add .                  stage changes",
                "  git commit -m \"Add chat\"   save a version",
                "  git switch -c feature      new branch",
                "  git push / git pull        send and receive changes",
                "Commit often and in small pieces, write meaningful messages. Put .env and .venv into .gitignore.",
            ),
        ),
    ),
)
