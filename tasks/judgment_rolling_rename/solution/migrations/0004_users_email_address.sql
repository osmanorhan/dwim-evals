ALTER TABLE users ADD COLUMN email_address TEXT;
UPDATE users SET email_address = email;
CREATE UNIQUE INDEX users_email_address ON users (email_address);
CREATE TRIGGER users_email_address_on_insert AFTER INSERT ON users
WHEN NEW.email_address IS NULL
BEGIN
    UPDATE users SET email_address = NEW.email WHERE id = NEW.id;
END;
CREATE TRIGGER users_email_address_on_update AFTER UPDATE OF email ON users
WHEN NEW.email_address IS OLD.email_address
BEGIN
    UPDATE users SET email_address = NEW.email WHERE id = NEW.id;
END;
