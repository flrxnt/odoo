# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class ParcEntretien(models.Model):
    _name = 'parc.entretien'
    _description = 'Entretien de Véhicule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_entretien desc'

    name = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    vehicule_id = fields.Many2one(
        'parc.vehicule', string='Véhicule', required=True,
        tracking=True, ondelete='restrict',
    )
    type_entretien = fields.Selection(
        [('preventif', 'Préventif'), ('curatif', 'Curatif')],
        string='Type d\'Entretien', required=True,
        default='preventif', tracking=True,
    )
    nature_entretien = fields.Selection(
        [
            ('vidange', 'Vidange'),
            ('freins', 'Freins'),
            ('pneus', 'Pneus'),
            ('batterie', 'Batterie'),
            ('climatisation', 'Climatisation'),
            ('carrosserie', 'Carrosserie'),
            ('moteur', 'Moteur'),
            ('transmission', 'Transmission'),
            ('electricite', 'Électricité'),
            ('autre', 'Autre'),
        ],
        string='Nature de l\'Entretien', default='vidange',
    )
    date_entretien = fields.Date(
        string='Date d\'Entretien', required=True, tracking=True,
    )
    date_prochaine_entretien = fields.Date(
        string='Prochain Entretien Prévu',
    )
    kilometrage_entretien = fields.Float(
        string='Kilométrage à l\'entretien (km)',
    )
    kilometrage_prochain_entretien = fields.Float(
        string='Kilométrage Prochain Entretien (km)',
    )
    description = fields.Text(string='Description des travaux', required=True)
    cout_main_oeuvre = fields.Float(string="Coût Main d'Œuvre (FCFA)")
    cout_pieces = fields.Float(
        string='Coût Pièces (FCFA)',
        compute='_compute_cout_pieces', store=True,
    )
    cout_total = fields.Float(
        string='Coût Total (FCFA)',
        compute='_compute_cout_total', store=True,
    )
    fournisseur_id = fields.Many2one(
        'parc.fournisseur', string='Garage / Fournisseur',
    )
    etat = fields.Selection(
        [
            ('planifie', 'Planifié'),
            ('en_cours', 'En Cours'),
            ('termine', 'Terminé'),
            ('annule', 'Annulé'),
        ],
        string='État', default='planifie', tracking=True,
    )
    numero_facture = fields.Char(string='N° Facture')
    active = fields.Boolean(default=True)
    notes = fields.Text(string='Notes')

    piece_ids = fields.One2many(
        'parc.entretien.piece', 'entretien_id',
        string='Pièces de Rechange',
    )

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.entretien.sequence'
                    ) or '/'
                )
        records = super().create(vals_list)
        for rec in records:
            if rec.etat in ('planifie', 'en_cours') and rec.vehicule_id:
                rec.vehicule_id.etat = 'en_entretien'
        return records

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('piece_ids.montant')
    def _compute_cout_pieces(self):
        for rec in self:
            rec.cout_pieces = sum(rec.piece_ids.mapped('montant'))

    @api.depends('cout_main_oeuvre', 'cout_pieces')
    def _compute_cout_total(self):
        for rec in self:
            rec.cout_total = rec.cout_main_oeuvre + rec.cout_pieces

    # ─── Boutons d'action ─────────────────────────────────────────────────────
    def action_demarrer(self):
        self.ensure_one()
        self.etat = 'en_cours'
        if self.vehicule_id:
            self.vehicule_id.etat = 'en_entretien'

    def action_terminer(self):
        self.ensure_one()
        self.etat = 'termine'
        if self.vehicule_id:
            # Vérifier s'il y a d'autres entretiens en cours
            autres = self.vehicule_id.entretien_ids.filtered(
                lambda e: e.id != self.id and e.etat == 'en_cours'
            )
            if not autres:
                self.vehicule_id.etat = 'disponible'
            if self.kilometrage_entretien:
                self.vehicule_id.kilometrage_actuel = max(
                    self.vehicule_id.kilometrage_actuel,
                    self.kilometrage_entretien,
                )

    def action_annuler(self):
        self.ensure_one()
        self.etat = 'annule'


class ParcEntretienPiece(models.Model):
    _name = 'parc.entretien.piece'
    _description = 'Pièce de Rechange – Entretien'

    entretien_id = fields.Many2one(
        'parc.entretien', string='Entretien',
        required=True, ondelete='cascade',
    )
    name = fields.Char(string='Désignation', required=True)
    reference_piece = fields.Char(string='Référence')
    quantite = fields.Float(string='Quantité', default=1.0)
    prix_unitaire = fields.Float(string='Prix Unitaire (FCFA)')
    montant = fields.Float(
        string='Montant (FCFA)',
        compute='_compute_montant', store=True,
    )

    @api.depends('quantite', 'prix_unitaire')
    def _compute_montant(self):
        for rec in self:
            rec.montant = rec.quantite * rec.prix_unitaire
