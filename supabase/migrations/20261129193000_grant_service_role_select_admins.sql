-- The delete-account Edge Function checks whether the caller is an administrator
-- before deleting any account data. Keep this read permission server-only:
-- do not grant SELECT to anon or authenticated.
GRANT SELECT ON TABLE public.admins TO service_role;
