-- APAGAR DATABASE CASO EXISTA
DROP DATABASE IF EXISTS estodolist;

-- CRIAR DATABASE
CREATE DATABASE estodolist;

-- USAR DATABASE
USE estodolist;

-- CRIAR TABELA

CREATE TABLE tarefa (
idTarefa INT PRIMARY KEY AUTO_INCREMENT,
nomeTarefa VARCHAR(30) NOT NULL,
descricao VARCHAR(100),
categoria VARCHAR(30) NOT NULL,
dataPrazo DATE NOT NULL,
prioridade ENUM('ALTA','MEDIA','BAIXA') NOT NULL,
status ENUM('Pendente','Concluída','Não realizada') DEFAULT 'Pendente'
);

INSERT INTO tarefa (nomeTarefa, descricao, categoria,
dataPrazo, prioridade, status)
VALUES
('Trabalho de História',
'Capítulo 4 e resumo de 2 páginas',
'Escola', '2026-12-10', 'ALTA', 'Pendente'),
('Lista de exercícios de Matemática',
 'Resolver exercícios sobre funções do 2º grau',
 'Escola', '2026-12-05', 'ALTA', 'Pendente'),

('Estudar Banco de Dados',
 'Revisar comandos SELECT, JOIN e INSERT',
 'Estudos', '2026-12-08', 'MEDIA', 'Pendente'),

('Organizar materiais escolares',
 'Separar PDFs, anotações e atividades por matéria',
 'Pessoal', '2026-12-12', 'BAIXA', 'Pendente'),

('Trabalho de Biologia',
 'Pesquisar sobre genética e elaborar apresentação',
 'Escola', '2026-12-15', 'MEDIA', 'Pendente');
SELECT * FROM tarefa;