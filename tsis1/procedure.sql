-- Процедура перемещения в группу (создает группу, если её нет)
CREATE OR REPLACE PROCEDURE move_to_group(p_name VARCHAR, p_group VARCHAR)
LANGUAGE plpgsql AS $$
DECLARE v_id INT;
BEGIN
    INSERT INTO groups (name) VALUES (p_group) ON CONFLICT (name) DO NOTHING;
    SELECT id INTO v_id FROM groups WHERE name = p_group;
    UPDATE contacts SET group_id = v_id WHERE first_name = p_name;
END; $$;

-- Расширенный поиск по всем полям
DROP FUNCTION IF EXISTS search_contacts(text);
CREATE OR REPLACE FUNCTION search_contacts(p_query TEXT)
RETURNS TABLE(id INT, first_name VARCHAR, email VARCHAR, grp VARCHAR) AS $$
BEGIN
    RETURN QUERY
    SELECT DISTINCT c.id, c.first_name, c.email, g.name
    FROM contacts c
    LEFT JOIN groups g ON c.group_id = g.id
    LEFT JOIN phones p ON c.id = p.contact_id
    WHERE c.first_name ILIKE '%' || p_query || '%'
       OR c.email ILIKE '%' || p_query || '%'
       OR p.phone ILIKE '%' || p_query || '%';
END; $$ LANGUAGE plpgsql;

-- Пагинация
CREATE OR REPLACE FUNCTION get_paginated_contacts(p_limit INT, p_offset INT)
RETURNS TABLE(id INT, name VARCHAR, phones TEXT) AS $$
BEGIN
    RETURN QUERY
    SELECT c.id, c.first_name, string_agg(p.phone, ', ')
    FROM contacts c
    LEFT JOIN phones p ON c.id = p.contact_id
    GROUP BY c.id 
    ORDER BY c.first_name 
    LIMIT p_limit OFFSET p_offset;
END; $$ LANGUAGE plpgsql;