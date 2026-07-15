-- Run this once in pgAdmin's Query Tool, connected as your postgres superuser.
-- Creates a dedicated role and database for Django to own from here on,
-- separate from whatever tables the earlier ChatGPT session created.
-- Safe to change the password below before running.

CREATE ROLE tims_app WITH LOGIN PASSWORD 'tims_dev_pw' CREATEDB;
CREATE DATABASE tims_db OWNER tims_app;
