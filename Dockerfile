# ============================================================
# Dockerfile – Odoo 16 + module gestion_parc_automobile
# ============================================================
FROM odoo:16.0

USER root

# ── Dépendances système supplémentaires (si nécessaire) ──
RUN apt-get update && apt-get install -y \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# ── Copie du module dans le dossier extra-addons ──
COPY ./gestion_parc_automobile /mnt/extra-addons/gestion_parc_automobile

# ── Correction des permissions ──
RUN chown -R odoo:odoo /mnt/extra-addons

# ── Configuration Odoo ──
COPY ./odoo.conf /etc/odoo/odoo.conf

USER odoo

EXPOSE 8069 8071 8072

CMD ["odoo", "--config=/etc/odoo/odoo.conf"]
