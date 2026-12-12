-- TractorHub Row-Level Security (RLS) Policies
-- Migration: 002_rls_policies.sql

-- Helper function to check if current user is admin
CREATE OR REPLACE FUNCTION is_admin(uid UUID)
RETURNS BOOLEAN AS $$
    SELECT EXISTS (
        SELECT 1 FROM user_roles
        WHERE user_id = uid AND role = 'admin'
    );
$$ LANGUAGE sql SECURITY DEFINER STABLE;

-- Enable RLS on all tables
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_addresses ENABLE ROW LEVEL SECURITY;
ALTER TABLE brands ENABLE ROW LEVEL SECURITY;
ALTER TABLE tractor_models ENABLE ROW LEVEL SECURITY;
ALTER TABLE tractor_specifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE tractor_images ENABLE ROW LEVEL SECURITY;
ALTER TABLE saved_comparisons ENABLE ROW LEVEL SECURITY;
ALTER TABLE tractor_listings ENABLE ROW LEVEL SECURITY;
ALTER TABLE listing_images ENABLE ROW LEVEL SECURITY;
ALTER TABLE listing_favourites ENABLE ROW LEVEL SECURITY;
ALTER TABLE equipment_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE equipment ENABLE ROW LEVEL SECURITY;
ALTER TABLE equipment_listings ENABLE ROW LEVEL SECURITY;
ALTER TABLE equipment_favourites ENABLE ROW LEVEL SECURITY;
ALTER TABLE dealers ENABLE ROW LEVEL SECURITY;
ALTER TABLE dealer_inventory ENABLE ROW LEVEL SECURITY;
ALTER TABLE dealer_verifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE mechanics ENABLE ROW LEVEL SECURITY;
ALTER TABLE services ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversation_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE message_attachments ENABLE ROW LEVEL SECURITY;
ALTER TABLE posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE post_images ENABLE ROW LEVEL SECURITY;
ALTER TABLE comments ENABLE ROW LEVEL SECURITY;
ALTER TABLE likes ENABLE ROW LEVEL SECURITY;
ALTER TABLE follows ENABLE ROW LEVEL SECURITY;
ALTER TABLE bookmarks ENABLE ROW LEVEL SECURITY;
ALTER TABLE owned_tractors ENABLE ROW LEVEL SECURITY;
ALTER TABLE service_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE maintenance_expenses ENABLE ROW LEVEL SECURITY;
ALTER TABLE enquiries ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- ==========================================
-- 1. PROFILES & ROLES
-- ==========================================
CREATE POLICY "Public profiles are viewable by everyone"
    ON profiles FOR SELECT USING (account_status = 'active' OR auth.uid() = id OR is_admin(auth.uid()));

CREATE POLICY "Users can insert own profile"
    ON profiles FOR INSERT WITH CHECK (auth.uid() = id);

CREATE POLICY "Users can update own profile"
    ON profiles FOR UPDATE USING (auth.uid() = id OR is_admin(auth.uid()));

CREATE POLICY "Users can view own roles"
    ON user_roles FOR SELECT USING (auth.uid() = user_id OR is_admin(auth.uid()));

-- Users can only assign non-admin roles to themselves
CREATE POLICY "Users can assign permitted non-admin roles"
    ON user_roles FOR INSERT
    WITH CHECK (auth.uid() = user_id AND role <> 'admin');

CREATE POLICY "Admins can manage all roles"
    ON user_roles FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Users manage own addresses"
    ON user_addresses FOR ALL USING (auth.uid() = user_id);

-- ==========================================
-- 2. TRACTOR CATALOGUE (Public Read, Admin Write)
-- ==========================================
CREATE POLICY "Public read brands" ON brands FOR SELECT USING (true);
CREATE POLICY "Admin write brands" ON brands FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Public read tractor_models" ON tractor_models FOR SELECT USING (true);
CREATE POLICY "Admin write tractor_models" ON tractor_models FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Public read tractor_specifications" ON tractor_specifications FOR SELECT USING (true);
CREATE POLICY "Admin write tractor_specifications" ON tractor_specifications FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Public read tractor_images" ON tractor_images FOR SELECT USING (true);
CREATE POLICY "Admin write tractor_images" ON tractor_images FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Users manage own saved comparisons"
    ON saved_comparisons FOR ALL USING (auth.uid() = user_id);

-- ==========================================
-- 3. TRACTOR MARKETPLACE
-- ==========================================
CREATE POLICY "Public read active tractor listings"
    ON tractor_listings FOR SELECT
    USING (status = 'active' OR auth.uid() = seller_id OR is_admin(auth.uid()));

CREATE POLICY "Authenticated users create own listings"
    ON tractor_listings FOR INSERT
    WITH CHECK (auth.uid() = seller_id);

CREATE POLICY "Sellers update own listings"
    ON tractor_listings FOR UPDATE
    USING (auth.uid() = seller_id OR is_admin(auth.uid()));

CREATE POLICY "Sellers delete own listings"
    ON tractor_listings FOR DELETE
    USING (auth.uid() = seller_id OR is_admin(auth.uid()));

CREATE POLICY "Public read listing images"
    ON listing_images FOR SELECT USING (true);

CREATE POLICY "Sellers manage own listing images"
    ON listing_images FOR ALL
    USING (
        EXISTS (SELECT 1 FROM tractor_listings WHERE id = listing_id AND seller_id = auth.uid())
        OR is_admin(auth.uid())
    );

CREATE POLICY "Users manage own listing favourites"
    ON listing_favourites FOR ALL USING (auth.uid() = user_id);

-- ==========================================
-- 4. EQUIPMENT MARKETPLACE
-- ==========================================
CREATE POLICY "Public read equipment_categories" ON equipment_categories FOR SELECT USING (true);
CREATE POLICY "Admin write equipment_categories" ON equipment_categories FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Public read equipment" ON equipment FOR SELECT USING (true);
CREATE POLICY "Admin write equipment" ON equipment FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Public read active equipment_listings"
    ON equipment_listings FOR SELECT
    USING (status = 'active' OR auth.uid() = seller_id OR is_admin(auth.uid()));

CREATE POLICY "Users manage own equipment_listings"
    ON equipment_listings FOR ALL
    USING (auth.uid() = seller_id OR is_admin(auth.uid()));

CREATE POLICY "Users manage own equipment_favourites"
    ON equipment_favourites FOR ALL USING (auth.uid() = user_id);

-- ==========================================
-- 5. DEALERS & MECHANICS
-- ==========================================
CREATE POLICY "Public read dealers"
    ON dealers FOR SELECT USING (verification_status <> 'suspended' OR auth.uid() = user_id OR is_admin(auth.uid()));

CREATE POLICY "Dealers manage own profile"
    ON dealers FOR ALL USING (auth.uid() = user_id OR is_admin(auth.uid()));

CREATE POLICY "Public read dealer_inventory" ON dealer_inventory FOR SELECT USING (true);
CREATE POLICY "Dealers manage own inventory"
    ON dealer_inventory FOR ALL
    USING (EXISTS (SELECT 1 FROM dealers WHERE id = dealer_id AND user_id = auth.uid()) OR is_admin(auth.uid()));

CREATE POLICY "Dealers and admins read verifications"
    ON dealer_verifications FOR SELECT
    USING (EXISTS (SELECT 1 FROM dealers WHERE id = dealer_id AND user_id = auth.uid()) OR is_admin(auth.uid()));

CREATE POLICY "Dealers submit verifications"
    ON dealer_verifications FOR INSERT
    WITH CHECK (EXISTS (SELECT 1 FROM dealers WHERE id = dealer_id AND user_id = auth.uid()));

CREATE POLICY "Admins update verifications"
    ON dealer_verifications FOR UPDATE USING (is_admin(auth.uid()));

CREATE POLICY "Public read mechanics" ON mechanics FOR SELECT USING (true);
CREATE POLICY "Mechanics manage own profile"
    ON mechanics FOR ALL USING (auth.uid() = user_id OR is_admin(auth.uid()));

CREATE POLICY "Public read services" ON services FOR SELECT USING (true);
CREATE POLICY "Mechanics manage own services"
    ON services FOR ALL
    USING (EXISTS (SELECT 1 FROM mechanics WHERE id = mechanic_id AND user_id = auth.uid()) OR is_admin(auth.uid()));

-- ==========================================
-- 6. REAL-TIME CHAT (Strict Member-Only Access)
-- ==========================================
CREATE POLICY "Members can view conversations"
    ON conversations FOR SELECT
    USING (EXISTS (SELECT 1 FROM conversation_members WHERE conversation_id = id AND user_id = auth.uid()));

CREATE POLICY "Authenticated users can create conversations"
    ON conversations FOR INSERT WITH CHECK (auth.uid() IS NOT NULL);

CREATE POLICY "Members can view conversation_members"
    ON conversation_members FOR SELECT
    USING (EXISTS (SELECT 1 FROM conversation_members cm WHERE cm.conversation_id = conversation_id AND cm.user_id = auth.uid()));

CREATE POLICY "Authenticated users can join/add members"
    ON conversation_members FOR INSERT WITH CHECK (auth.uid() IS NOT NULL);

CREATE POLICY "Members can update own membership"
    ON conversation_members FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Members can read messages"
    ON messages FOR SELECT
    USING (EXISTS (SELECT 1 FROM conversation_members WHERE conversation_id = messages.conversation_id AND user_id = auth.uid()));

CREATE POLICY "Members can send messages"
    ON messages FOR INSERT
    WITH CHECK (
        auth.uid() = sender_id
        AND EXISTS (
            SELECT 1 FROM conversation_members
            WHERE conversation_id = messages.conversation_id
              AND user_id = auth.uid()
              AND is_blocked = FALSE
        )
    );

CREATE POLICY "Members can view message attachments"
    ON message_attachments FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM messages m
            JOIN conversation_members cm ON cm.conversation_id = m.conversation_id
            WHERE m.id = message_id AND cm.user_id = auth.uid()
        )
    );

CREATE POLICY "Senders can insert message attachments"
    ON message_attachments FOR INSERT WITH CHECK (auth.uid() = uploader_id);

-- ==========================================
-- 7. COMMUNITY
-- ==========================================
CREATE POLICY "Public read active posts"
    ON posts FOR SELECT USING (is_removed = FALSE OR auth.uid() = author_id OR is_admin(auth.uid()));

CREATE POLICY "Authenticated users create posts"
    ON posts FOR INSERT WITH CHECK (auth.uid() = author_id);

CREATE POLICY "Authors and admins update posts"
    ON posts FOR UPDATE USING (auth.uid() = author_id OR is_admin(auth.uid()));

CREATE POLICY "Authors and admins delete posts"
    ON posts FOR DELETE USING (auth.uid() = author_id OR is_admin(auth.uid()));

CREATE POLICY "Public read post_images" ON post_images FOR SELECT USING (true);
CREATE POLICY "Authors manage post_images"
    ON post_images FOR ALL
    USING (EXISTS (SELECT 1 FROM posts WHERE id = post_id AND author_id = auth.uid()) OR is_admin(auth.uid()));

CREATE POLICY "Public read active comments"
    ON comments FOR SELECT USING (is_removed = FALSE OR auth.uid() = author_id OR is_admin(auth.uid()));

CREATE POLICY "Authenticated users create comments"
    ON comments FOR INSERT WITH CHECK (auth.uid() = author_id);

CREATE POLICY "Authors and admins manage comments"
    ON comments FOR UPDATE USING (auth.uid() = author_id OR is_admin(auth.uid()));

CREATE POLICY "Public read likes" ON likes FOR SELECT USING (true);
CREATE POLICY "Users manage own likes" ON likes FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Public read follows" ON follows FOR SELECT USING (true);
CREATE POLICY "Users manage own follows" ON follows FOR ALL USING (auth.uid() = follower_id);

CREATE POLICY "Users manage own bookmarks" ON bookmarks FOR ALL USING (auth.uid() = user_id);

-- ==========================================
-- 8. OWNERSHIP DASHBOARD (Private to Owner)
-- ==========================================
CREATE POLICY "Owners manage own tractors"
    ON owned_tractors FOR ALL USING (auth.uid() = owner_id);

CREATE POLICY "Owners manage own service records"
    ON service_records FOR ALL USING (auth.uid() = owner_id);

CREATE POLICY "Owners manage own maintenance expenses"
    ON maintenance_expenses FOR ALL USING (auth.uid() = owner_id);

-- ==========================================
-- 9. PLATFORM TABLES
-- ==========================================
CREATE POLICY "Users view own enquiries"
    ON enquiries FOR SELECT USING (auth.uid() = sender_id OR auth.uid() = recipient_id OR is_admin(auth.uid()));

CREATE POLICY "Users create enquiries"
    ON enquiries FOR INSERT WITH CHECK (auth.uid() = sender_id);

CREATE POLICY "Recipients update enquiry status"
    ON enquiries FOR UPDATE USING (auth.uid() = recipient_id OR is_admin(auth.uid()));

CREATE POLICY "Public read reviews" ON reviews FOR SELECT USING (true);
CREATE POLICY "Users manage own reviews" ON reviews FOR ALL USING (auth.uid() = reviewer_id);

CREATE POLICY "Users create reports" ON reports FOR INSERT WITH CHECK (auth.uid() = reporter_id);
CREATE POLICY "Reporters and admins view reports"
    ON reports FOR SELECT USING (auth.uid() = reporter_id OR is_admin(auth.uid()));
CREATE POLICY "Admins update reports" ON reports FOR UPDATE USING (is_admin(auth.uid()));

CREATE POLICY "Users manage own notifications"
    ON notifications FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "Admins manage admin_actions"
    ON admin_actions FOR ALL USING (is_admin(auth.uid()));

CREATE POLICY "Admins view audit_logs"
    ON audit_logs FOR SELECT USING (is_admin(auth.uid()));
