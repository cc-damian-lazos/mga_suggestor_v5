'use strict';
/**
 * Colección `organizations`: identidad de carriers, MGAs, brokers y equipos.
 * NO contiene guidelines (eso vive en `guidelineSets`); solo identidad, rating,
 * aliases, contactos y códigos de agencia. Se referencia desde `markets`.
 */
const { Schema, model } = require('mongoose');
const { ORG_TYPES, ADMITTED_STATUS, US_STATES } = require('./common');

const ContactSchema = new Schema({
  name: { type: String },
  role: { type: String },
  phone: { type: String },
  email: { type: String },
  url: { type: String },
  note: { type: String },
}, { _id: false });

const OrganizationSchema = new Schema({
  slug: { type: String, required: true, unique: true, index: true }, // "amwins", "nico", "progressive"
  name: { type: String, required: true },                            // "AmWINS Group, Inc"
  legalName: { type: String },
  type: { type: String, enum: ORG_TYPES, required: true, index: true },
  aliases: { type: [String], default: [] },        // RPS <-> LSR (misma entidad)
  sameEntityAs: { type: Schema.Types.ObjectId, ref: 'Organization' }, // dedup RPS/LSR
  amBestRating: { type: String },                  // "A++", "A+", "B", "Non-Rated"
  admittedStatus: { type: String, enum: ADMITTED_STATUS, default: 'unknown' },
  licensedStates: { type: [String], enum: US_STATES, default: [] }, // footprint de la agencia para "all_licensed"
  agencyCodes: [{ code: String, carrier: String, note: String }],    // Progressive 24673
  contacts: { type: [ContactSchema], default: [] },
  logoFile: { type: String },
  notes: { type: [String], default: [] },
  active: { type: Boolean, default: true },
}, { timestamps: true, collection: 'organizations' }); // nombre explícito (Mongoose pluralizaría en minúsculas)

OrganizationSchema.index({ type: 1, active: 1 });
OrganizationSchema.index({ aliases: 1 });

module.exports = model('Organization', OrganizationSchema);