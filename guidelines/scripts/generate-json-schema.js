'use strict';
/**
 * Genera schema/generated/<colección>.schema.json a partir de los modelos Mongoose.
 *
 * Mongoose (schema/*.js) define la ESTRUCTURA; schema/enums.json define los VOCABULARIOS.
 * Este script produce un JSON Schema (draft 2020-12) que describe los documentos en su
 * forma FUENTE (los JSON de official/): referencias como slug y fechas como string ISO.
 * Anotaciones para quien lo consuma (cargador Python, validador $jsonSchema de MongoDB):
 *   x-bsonType : "objectId" | "date"  → tipo con el que se guarda en MongoDB
 *   x-ref      : modelo referenciado (el slug del JSON fuente se resuelve a su _id)
 *   x-kind     : "subdocument" (sub-esquema Mongoose) | "nested" (objeto anidado simple)
 *   default    : default de Mongoose (el cargador lo aplica solo si la clave falta)
 *   x-collection / x-indexes : nombre de colección e índices declarados en el modelo
 *
 * Uso:  npm run gen:schema      (volver a correrlo cada vez que cambie schema/*.js o enums.json)
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'schema', 'generated');
const MODELS = [
  require(path.join(ROOT, 'schema', 'organizations.js')),
  require(path.join(ROOT, 'schema', 'guidelineSets.js')),
  require(path.join(ROOT, 'schema', 'markets.js')),
];

const plain = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));

function defaultOf(p) {
  if (!p.options || !('default' in p.options)) {
    // Mongoose inicializa todo array en [] aunque no declare default.
    return p.instance === 'Array' ? [] : undefined;
  }
  const d = p.options.default;
  return plain(typeof d === 'function' ? d() : d);
}

function withNull(schema, required) {
  if (required) return schema;
  const s = { ...schema };
  if (s.type) s.type = Array.isArray(s.type) ? [...s.type, 'null'] : [s.type, 'null'];
  if (s.enum) s.enum = [...s.enum, null];
  return s;
}

/** Esquema JSON de un SchemaType (sin manejar null/default). */
function typeSchema(p) {
  switch (p.instance) {
    case 'String': {
      const s = { type: 'string' };
      if (p.enumValues && p.enumValues.length) s.enum = [...p.enumValues];
      return s;
    }
    case 'Number': return { type: 'number' };
    case 'Boolean': return { type: 'boolean' };
    case 'Date': return { type: 'string', format: 'date-time', 'x-bsonType': 'date' };
    case 'ObjectId': {
      const s = { type: 'string', 'x-bsonType': 'objectId' };
      if (p.options && p.options.ref) s['x-ref'] = p.options.ref;
      return s;
    }
    case 'Mixed': return {};
    case 'Map': {
      const inner = p.$__schemaType ? typeSchema(p.$__schemaType) : {};
      return { type: 'object', additionalProperties: inner };
    }
    case 'Embedded':
      return { ...objectSchema(p.schema), 'x-kind': 'subdocument' };
    case 'Array': {
      if (p.schema) return { type: 'array', items: { ...objectSchema(p.schema), 'x-kind': 'subdocument' } };
      const inner = p.embeddedSchemaType ? typeSchema(p.embeddedSchemaType) : {};
      return { type: 'array', items: inner };
    }
    default:
      throw new Error(`Tipo Mongoose no soportado: ${p.instance} (${p.path})`);
  }
}

function pathSchema(p) {
  const required = !!p.isRequired;
  const s = withNull(typeSchema(p), required || p.instance === 'Array');
  const d = defaultOf(p);
  if (d !== undefined) s.default = d;
  return { schema: s, required };
}

/** Reconstruye el objeto a partir de las rutas con puntos de un Schema. */
function objectSchema(schema) {
  const root = { type: 'object', properties: {}, required: [], additionalProperties: false };
  const nodeFor = (parts) => {
    let node = root;
    for (const part of parts) {
      if (!node.properties[part]) {
        node.properties[part] = {
          type: 'object', properties: {}, required: [], additionalProperties: false, 'x-kind': 'nested',
        };
      }
      node = node.properties[part];
    }
    return node;
  };
  for (const [name, p] of Object.entries(schema.paths)) {
    if (name.includes('$*')) continue; // valor de un Map: ya descrito en el Map
    const parts = name.split('.');
    const leaf = parts.pop();
    const parent = nodeFor(parts);
    const { schema: s, required } = pathSchema(p);
    parent.properties[leaf] = s;
    if (required) parent.required.push(leaf);
  }
  const clean = (node) => {
    if (node.properties) {
      if (Array.isArray(node.required) && !node.required.length) delete node.required;
      Object.values(node.properties).forEach(clean);
    }
    if (node.items) clean(node.items);
  };
  clean(root);
  return root;
}

fs.mkdirSync(OUT, { recursive: true });
for (const model of MODELS) {
  const collection = model.collection.collectionName;
  const out = {
    $schema: 'https://json-schema.org/draft/2020-12/schema',
    $comment: 'GENERADO por scripts/generate-json-schema.js desde schema/*.js + schema/enums.json. No editar a mano.',
    title: model.modelName,
    'x-collection': collection,
    'x-indexes': model.schema.indexes().map(([fields, options]) => ({ fields, options: plain(options) })),
    ...objectSchema(model.schema),
  };
  const file = path.join(OUT, `${collection}.schema.json`);
  fs.writeFileSync(file, JSON.stringify(out, null, 2) + '\n');
  console.log(`✔ ${path.relative(ROOT, file)}  (${Object.keys(out.properties).length} campos raíz, ${out['x-indexes'].length} índices)`);
}
