from database import consultar_tarefa

tarefa = consultar_tarefa()
print(len(tarefa), "tarefa(s) no banco")
for tarefa in tarefa:
    print(tarefa)