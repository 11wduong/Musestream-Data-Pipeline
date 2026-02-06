source .env

export PGPASSWORD=$REDSHIFT_PASSWORD

psql -h "$REDSHIFT_HOST" \
     -p "$REDSHIFT_PORT" \
     -d "$REDSHIFT_DB" \
     -U "$REDSHIFT_USER" \
     -c "TRUNCATE TABLE rating_interaction, request_interaction;"
