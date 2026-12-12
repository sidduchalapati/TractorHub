-- TractorHub Storage Buckets & Policies
-- Migration: 003_storage_buckets.sql

INSERT INTO storage.buckets (id, name, public)
VALUES
    ('avatars', 'avatars', true),
    ('listings', 'listings', true),
    ('equipment', 'equipment', true),
    ('community', 'community', true),
    ('documents', 'documents', false),
    ('chat-attachments', 'chat-attachments', false)
ON CONFLICT (id) DO NOTHING;

-- Public read for public buckets
CREATE POLICY "Public read avatars" ON storage.objects FOR SELECT USING (bucket_id = 'avatars');
CREATE POLICY "Public read listings" ON storage.objects FOR SELECT USING (bucket_id = 'listings');
CREATE POLICY "Public read equipment" ON storage.objects FOR SELECT USING (bucket_id = 'equipment');
CREATE POLICY "Public read community" ON storage.objects FOR SELECT USING (bucket_id = 'community');

-- Authenticated upload to user-scoped folder: <bucket>/<user_id>/<filename>
CREATE POLICY "Authenticated users upload own avatars"
    ON storage.objects FOR INSERT
    WITH CHECK (bucket_id = 'avatars' AND auth.uid()::text = (storage.foldername(name))[1]);

CREATE POLICY "Authenticated users upload own listings"
    ON storage.objects FOR INSERT
    WITH CHECK (bucket_id = 'listings' AND auth.uid()::text = (storage.foldername(name))[1]);

CREATE POLICY "Authenticated users upload own equipment"
    ON storage.objects FOR INSERT
    WITH CHECK (bucket_id = 'equipment' AND auth.uid()::text = (storage.foldername(name))[1]);

CREATE POLICY "Authenticated users upload own community"
    ON storage.objects FOR INSERT
    WITH CHECK (bucket_id = 'community' AND auth.uid()::text = (storage.foldername(name))[1]);

CREATE POLICY "Authenticated users manage own documents"
    ON storage.objects FOR ALL
    USING (bucket_id = 'documents' AND auth.uid()::text = (storage.foldername(name))[1]);

CREATE POLICY "Authenticated users upload chat attachments"
    ON storage.objects FOR INSERT
    WITH CHECK (bucket_id = 'chat-attachments' AND auth.uid()::text = (storage.foldername(name))[1]);

CREATE POLICY "Authenticated users read chat attachments"
    ON storage.objects FOR SELECT
    USING (bucket_id = 'chat-attachments' AND auth.uid() IS NOT NULL);
