#!/usr/bin/env node

import { ΩRuntime } from '../runtime/omega_runtime.js';
import { ΩInvariantVerifier } from '../verifier/verifier.js';
import { InMemoryTrace } from '../verifier/trace.js';
import { certificateHashFromReport } from '../system/certification.js';
import { createRuntimeConfig } from './verify_omega_helpers/create_config.js';
import { createTestInput } from './verify_omega_helpers/create_input.js';

async function main() {
  console.log('🔍 Ω-Verifier v1.0.0 FINAL (Evidence Hash)');
  console.log('='.repeat(50));

  // Seed controlable desde variable de entorno
  const seed = process.env.OMEGA_VERIFY_SEED ?
    Number(process.env.OMEGA_VERIFY_SEED) : 42;

  console.log(`✅ Seed determinista: ${seed}`);
  console.log(`📊 Modo: ${process.env.CI ? 'CI/CD' : 'local'}`);

  // 1. Configurar traza
  const trace = new InMemoryTrace({
    maxEvents: 200_000,
    meta: {
      mode: "cli",
      timestamp: new Date().toISOString(),
      seed,
      nodeVersion: process.version,
      ci: !!process.env.CI
    }
  });

  // 2. Crear runtime instrumentado
  const runtime = new ΩRuntime(
    createRuntimeConfig(),
    { tracer: trace }
  );

  // 3. Configurar verificador
  const verifier = new ΩInvariantVerifier<any, any>({
    version: "Ω-VERIFIER/1.0.0-EVIDENCE",
    replayRuns: 3,
    forbidExternalWrites: true,
    maxTraceEvents: 200_000,
  });

  // 4. Generar input de prueba 100% determinista
  const input = createTestInput({ seed });
  console.log(`\n📥 Input generado:`);
  console.log(`   ID: ${input.metadata.testId}`);
  console.log(`   Seed: ${input.metadata.seed}`);
  console.log(`   Timestamp: ${input.timestamp}`);

  // 5. Ejecutar verificación
  console.log('\n🚀 Ejecutando verificación...');
  const startTime = Date.now();

  const report = await verifier.verify(
    runtime as any,
    trace,
    {
      input,
      replayRuns: 3,
      traceMeta: {
        testType: "synthetic",
        seed,
        deterministic: true
      }
    }
  );

  const elapsed = Date.now() - startTime;

  // 6. Calcular certificado de integridad
  const certHash = certificateHashFromReport(report);

  // 7. Mostrar resultados
  console.log('\n📊 RESULTADOS DE VERIFICACIÓN:');
  console.log('='.repeat(50));

  console.log(`Estado: ${report.valid ? '✅ APROBADO' : '❌ FALLIDO'}`);
  console.log(`Tiempo: ${elapsed}ms`);
  console.log(`Seed: ${seed}`);
  console.log(`Trace ID: ${report.traceId}`);
  console.log(`Eventos registrados: ${trace.trace.events.length}`);

  // Evidence hash
  if (report.outputEvidenceHash) {
    console.log(`\n🔐 Evidence hash (output):`);
    console.log(`   ${report.outputEvidenceHash}`);
  }

  // Replay evidence
  if (report.replayEvidence?.length) {
    console.log('\n🔁 EVIDENCE POR REPLAY RUN:');
    const allSame = report.replayEvidence.every((r: { run: number; outputEvidenceHash: string }) => 
      r.outputEvidenceHash === report.outputEvidenceHash
    );

    report.replayEvidence.forEach((r: { run: number; outputEvidenceHash: string }) => {
      const match = r.outputEvidenceHash === report.outputEvidenceHash;
      console.log(`  run ${r.run}: ${r.outputEvidenceHash} ${match ? '✅' : '⚠️'}`);
    });

    console.log(`  Determinismo: ${allSame ? '✅ PERFECTO' : '⚠️ DRIFT DETECTED'}`);
  }

  // Certificate hash
  console.log(`\n📜 Certificado de integridad:`);
  console.log(`   ${certHash}`);

  // Detalle de invariantes
  console.log('\n🔍 DETALLE DE INVARIANTES:');
  report.results.forEach((result: { name: string; holds: boolean; proof?: string; counterexample?: any }, i: number) => {
    const icon = result.holds ? '✅' : '❌';
    console.log(`${icon} ${result.name}: ${result.holds ? 'CUMPLE' : 'VIOLA'}`);
    if (result.proof) console.log(`   Proof: ${result.proof}`);
    if (!result.holds && result.counterexample) {
      console.log(`   Contraejemplo: ${JSON.stringify(result.counterexample)}`);
    }
  });

  // Verificar hash de θ
  const thetaEvents = trace.trace.events.filter((e: any) => 
    e.type === 'theta_snapshot' || e.type === 'theta_used'
  );
  if (thetaEvents.length >= 2) {
    const snapshotHash = thetaEvents.find((e: any) => e.type === 'theta_snapshot')?.data?.thetaHash;
    const usedHash = thetaEvents.find((e: any) => e.type === 'theta_used')?.data?.thetaHash;
    console.log(`✅ Hash θ matches: ${snapshotHash === usedHash}`);
  }

  // Salir con código apropiado
  if (!report.valid) {
    console.error('\n❌ VERIFICACIÓN FALLIDA');
    process.exit(1);
  }

  console.log('\n✅ TODOS LOS INVARIANTES VERIFICADOS CORRECTAMENTE');
  console.log('Ω-System está operando dentro de las especificaciones formales.');

  // Guardar reporte para reproducción
  const fs = await import('fs');
  const reportDir = './verification_reports';
  if (!fs.existsSync(reportDir)) fs.mkdirSync(reportDir, { recursive: true });

  const filename = `${reportDir}/verification_${seed}_${Date.now()}.json`;
  const fullReport = {
    ...report,
    certificateHash: certHash,
    environment: {
      node: process.version,
      platform: process.platform,
      arch: process.arch,
      seed,
      timestamp: new Date().toISOString()
    }
  };

  fs.writeFileSync(filename, JSON.stringify(fullReport, null, 2));
  console.log(`\n📄 Reporte completo guardado en: ${filename}`);

  // Generar comando para reproducción exacta
  console.log(`\n🔄 Para reproducir exactamente:`);
  console.log(`   OMEGA_VERIFY_SEED=${seed} npm run verify`);

  // En CI, también mostrar summary compacto
  if (process.env.CI) {
    console.log(`\n📋 CI SUMMARY: ${report.valid ? 'PASS' : 'FAIL'} | ` +
                `Evidence: ${report.outputEvidenceHash?.slice(0, 8)} | ` +
                `Time: ${elapsed}ms`);
  }
}

main().catch(error => {
  console.error('\n💥 ERROR CRÍTICO EN VERIFICADOR:');
  console.error(error);
  process.exit(2);
});