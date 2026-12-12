-- TractorHub Initial Reference & Sample Catalogue Data
-- Migration: 004_seed_data.sql

-- Equipment Categories
INSERT INTO equipment_categories (name, slug, description, icon_name) VALUES
    ('Rotavators', 'rotavators', 'Rotary tillers for primary and secondary soil preparation.', 'disc'),
    ('Cultivators', 'cultivators', 'Spring-loaded and rigid tyne cultivators for tilling.', 'layers'),
    ('Trailers', 'trailers', 'Hydraulic and non-tipping agricultural trailers.', 'truck'),
    ('Ploughs', 'ploughs', 'MB ploughs, disc ploughs, and reversible ploughs.', 'tool'),
    ('Seed Drills', 'seed-drills', 'Zero-till and multi-crop seed-cum-fertilizer drills.', 'sprout'),
    ('Sprayers', 'sprayers', 'Tractor-mounted boom and orchard sprayers.', 'droplet'),
    ('Harvesting Equipment', 'harvesting-equipment', 'Reapers, threshers, and harvester attachments.', 'wheat'),
    ('Tractor Attachments', 'tractor-attachments', 'Loaders, dozers, post-hole diggers, and levellers.', 'wrench'),
    ('Other Agricultural Equipment', 'other-agricultural-equipment', 'General farm implements and accessories.', 'package')
ON CONFLICT (slug) DO NOTHING;

-- Popular Indian Tractor Brands
INSERT INTO brands (name, slug, country, description, is_popular) VALUES
    ('Mahindra', 'mahindra', 'India', 'India''s largest tractor manufacturer known for rugged reliability.', true),
    ('Swaraj', 'swaraj', 'India', 'Popular Indian tractor brand engineered for local farming conditions.', true),
    ('John Deere', 'john-deere', 'USA / India', 'Global agricultural machinery leader with strong Indian presence.', true),
    ('Sonalika', 'sonalika', 'India', 'Leading Indian tractor exporter and domestic manufacturer.', true),
    ('TAFE', 'tafe', 'India', 'Tractors and Farm Equipment Limited, maker of Massey Ferguson in India.', true),
    ('Escorts Kubota', 'escorts-kubota', 'India / Japan', 'Manufacturer of Farmtrac, Powertrac, and Kubota tractors.', true),
    ('New Holland', 'new-holland', 'Global / India', 'Known for high-efficiency agricultural tractors in India.', true),
    ('Eicher', 'eicher', 'India', 'Trusted for fuel-efficient utility tractors.', true)
ON CONFLICT (slug) DO NOTHING;

-- Sample Tractor Models (Clearly marked as reference/sample catalogue entries)
WITH b AS (SELECT id, slug FROM brands)
INSERT INTO tractor_models (
    brand_id, name, slug, horsepower, drive_type, transmission_type,E
    engine_capacity_cc, lifting_capacity_kg, price_min_inr, price_max_inr,
    summary, is_featured, spec_verified, spec_source
) VALUES
    ((SELECT id FROM b WHERE slug='mahindra'), 'Mahindra 575 DI XP Plus', 'mahindra-575-di-xp-plus', 47, '2WD', 'Partial Constant Mesh', 2979, 1500, 690000, 740000, '47 HP utility tractor suited for rotavator, cultivator, and haulage.', true, false, 'Reference catalogue entry - verify with local dealer'),
    ((SELECT id FROM b WHERE slug='swaraj'), 'Swaraj 744 FE', 'swaraj-744-fe', 48, '2WD', 'Combination of Constant & Sliding Mesh', 3136, 1700, 710000, 765000, '48 HP all-rounder tractor popular across Indian farms.', true, false, 'Reference catalogue entry - verify with local dealer'),
    ((SELECT id FROM b WHERE slug='john-deere'), 'John Deere 5050 D', 'john-deere-5050-d', 50, '2WD / 4WD', 'Collarshift', 2900, 1600, 810000, 890000, '50 HP heavy-duty tractor with planetary gear reduction.', true, false, 'Reference catalogue entry - verify with local dealer'),
    ((SELECT id FROM b WHERE slug='sonalika'), 'Sonalika DI 745 III', 'sonalika-di-745-iii', 50, '2WD', 'Constant Mesh', 3065, 1800, 680000, 735000, '50 HP tractor with high torque backup for heavy implements.', true, false, 'Reference catalogue entry - verify with local dealer'),
    ((SELECT id FROM b WHERE slug='tafe'), 'Massey Ferguson 241 DI', 'massey-ferguson-241-di', 42, '2WD', 'Sliding Mesh / Partial Constant Mesh', 2500, 1700, 640000, 695000, '42 HP fuel-efficient tractor for multi-purpose farming.', false, false, 'Reference catalogue entry - verify with local dealer'),
    ((SELECT id FROM b WHERE slug='new-holland'), 'New Holland 3630 TX Plus', 'new-holland-3630-tx-plus', 55, '2WD / 4WD', 'Full Constant Mesh', 2931, 1700, 820000, 910000, '55 HP high-performance tractor for commercial farming.', true, false, 'Reference catalogue entry - verify with local dealer')
ON CONFLICT (slug) DO NOTHING;
