import { createClient } from '@supabase/supabase-js';

// Run this script locally via ts-node to verify RLS
const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabaseKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || '';

if (!supabaseUrl || !supabaseKey) {
  console.error("Missing Supabase credentials in environment.");
  process.exit(1);
}

const supabase = createClient(supabaseUrl, supabaseKey);

async function verifyRLS() {
  console.log("Testing Waitlist RLS...");
  
  // 1. Insert should succeed
  const testEmail = `test_${Date.now()}@example.com`;
  const { error: insertError } = await supabase.from('waitlist').insert([{ email: testEmail }]);
  if (insertError) {
    console.error("❌ INSERT failed but should have succeeded:", insertError.message);
  } else {
    console.log("✅ INSERT waitlist succeeded (expected).");
  }

  // 2. Select should fail (or return 0 rows if RLS hides them)
  const { data, error: selectError } = await supabase.from('waitlist').select('*');
  if (selectError) {
    console.log("✅ SELECT waitlist blocked by RLS (expected).", selectError.message);
  } else if (data && data.length === 0) {
    console.log("✅ SELECT waitlist returned 0 rows due to RLS (expected).");
  } else {
    console.error("❌ SELECT waitlist returned data to anon user! RLS IS BROKEN.");
  }
}

verifyRLS().catch(console.error);
