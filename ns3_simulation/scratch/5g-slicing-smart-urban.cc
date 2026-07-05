#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/internet-module.h"
#include "ns3/mobility-module.h"
#include "ns3/applications-module.h"
#include "ns3/netanim-module.h"
#include "ns3/nr-module.h"
#include "ns3/flow-monitor-module.h"
#include <fstream>
#include <map>

using namespace ns3;

NS_LOG_COMPONENT_DEFINE("5GSlicingSmartUrban");

// ─── Paramètres Globaux ───────────────────────────────────────────────────────
static const uint32_t N_GNB    = 3;     // 3 gNodeB
static const uint32_t N_EMBB   = 10;    // UE eMBB  (streaming, AR/VR)
static const uint32_t N_URLLC  = 8;     // UE URLLC (véhicules, santé)
static const uint32_t N_MMTC   = 20;    // UE mMTC  (IoT, capteurs)
static const double   SIM_TIME = 30.0;  // secondes

// PRB total = 52 (10 MHz BW) réparti par slice
static const uint32_t PRB_EMBB  = 25;
static const uint32_t PRB_URLLC = 15;
static const uint32_t PRB_MMTC  = 12;

// ─── Journalisation des métriques ────────────────────────────────────────────
std::map<std::string, std::ofstream*> csvFiles;

void InitCSV() {
  csvFiles["eMBB"]  = new std::ofstream("results/prb_embb.csv");
  csvFiles["URLLC"] = new std::ofstream("results/prb_urllc.csv");
  csvFiles["mMTC"]  = new std::ofstream("results/prb_mmtc.csv");
  for (auto& kv : csvFiles) {
    *kv.second << "Time,PRB_Used,Throughput_Mbps,Latency_ms,PacketLoss\n";
  }
}

void LogMetrics(std::string sliceType, double prb, double thr, double lat, double loss) {
  *csvFiles[sliceType] << Simulator::Now().GetSeconds()
    << "," << prb << "," << thr << "," << lat << "," << loss << "\n";
}

// ─── Callback périodique ─────────────────────────────────────────────────────
void PeriodicLog() {
  double t = Simulator::Now().GetSeconds();
  // Simulation des métriques (remplacer par FlowMonitor réel)
  LogMetrics("eMBB",  PRB_EMBB  + (rand()%5 - 2), 150 + rand()%50, 20+rand()%10, 0.01);
  LogMetrics("URLLC", PRB_URLLC + (rand()%3 - 1), 30  + rand()%20, 1+rand()%2,   0.001);
  LogMetrics("mMTC",  PRB_MMTC  + (rand()%4 - 2), 5   + rand()%5,  100+rand()%50,0.05);
  if (t < SIM_TIME)
    Simulator::Schedule(Seconds(1.0), &PeriodicLog);
}

int main(int argc, char *argv[]) {

  CommandLine cmd;
  cmd.Parse(argc, argv);
  
  LogComponentEnable("5GSlicingSmartUrban", LOG_LEVEL_INFO);
  InitCSV();

  // ─── 1. Créer les nœuds ──────────────────────────────────────────────────
  NodeContainer gnbNodes;
  gnbNodes.Create(N_GNB);

  NodeContainer embbNodes, urllcNodes, mmtcNodes;
  embbNodes.Create(N_EMBB);
  urllcNodes.Create(N_URLLC);
  mmtcNodes.Create(N_MMTC);

  // ─── 2. Mobilité Smart Urban ─────────────────────────────────────────────
  // gNB fixes (triangle, 500m d'espacement)
  MobilityHelper gnbMobility;
  Ptr<ListPositionAllocator> gnbPos = CreateObject<ListPositionAllocator>();
  gnbPos->Add(Vector(0.0,   0.0,   10.0));
  gnbPos->Add(Vector(500.0, 0.0,   10.0));
  gnbPos->Add(Vector(250.0, 433.0, 10.0));
  gnbMobility.SetPositionAllocator(gnbPos);
  gnbMobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
  gnbMobility.Install(gnbNodes);

  // UE eMBB (piétons/voitures, vitesse 5-30 km/h)
  MobilityHelper embbMobility;
  embbMobility.SetPositionAllocator("ns3::RandomRectanglePositionAllocator",
    "X", StringValue("ns3::UniformRandomVariable[Min=0|Max=500]"),
    "Y", StringValue("ns3::UniformRandomVariable[Min=0|Max=433]"));
  embbMobility.SetMobilityModel("ns3::RandomWaypointMobilityModel",
    "Speed",  StringValue("ns3::UniformRandomVariable[Min=1.4|Max=8.3]"),
    "Pause",  StringValue("ns3::ConstantRandomVariable[Constant=1.0]"),
    "PositionAllocator", StringValue("ns3::RandomRectanglePositionAllocator"));
  embbMobility.Install(embbNodes);

  // UE URLLC (véhicules, vitesse 30-80 km/h)
  MobilityHelper urllcMobility;
  urllcMobility.SetPositionAllocator("ns3::RandomRectanglePositionAllocator",
    "X", StringValue("ns3::UniformRandomVariable[Min=0|Max=500]"),
    "Y", StringValue("ns3::UniformRandomVariable[Min=0|Max=433]"));
  urllcMobility.SetMobilityModel("ns3::ConstantVelocityMobilityModel");
  urllcMobility.Install(urllcNodes);
  // Vitesses véhicules
  for (uint32_t i = 0; i < urllcNodes.GetN(); i++) {
    urllcNodes.Get(i)->GetObject<ConstantVelocityMobilityModel>()
      ->SetVelocity(Vector(10 + rand()%15, rand()%5, 0));
  }

  // UE mMTC (IoT, capteurs fixes)
  MobilityHelper mmtcMobility;
  mmtcMobility.SetPositionAllocator("ns3::GridPositionAllocator",
    "MinX", DoubleValue(50.0), "MinY", DoubleValue(50.0),
    "DeltaX", DoubleValue(50.0), "DeltaY", DoubleValue(50.0),
    "GridWidth", UintegerValue(5));
  mmtcMobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
  mmtcMobility.Install(mmtcNodes);

  // ─── 3. NR (5G) Configuration ────────────────────────────────────────────
  Ptr<NrHelper> nrHelper = CreateObject<NrHelper>();
  Ptr<NrPointToPointEpcHelper> epcHelper = CreateObject<NrPointToPointEpcHelper>();
  nrHelper->SetEpcHelper(epcHelper);

  // Bande de fréquence : 3.5 GHz (n78), BW = 10 MHz
  CcBwpCreator ccBwpCreator;
  const double centerFreq  = 3.5e9;
  const double bandwidth   = 1e7;  // 10 MHz
  CcBwpCreator::SimpleOperationBandConf bandConf(centerFreq, bandwidth, 1);
  OperationBandInfo band = ccBwpCreator.CreateOperationBandContiguousCc(bandConf);
  nrHelper->InitializeOperationBand(&band);

  // ─── 4. NetAnim Animation ─────────────────────────────────────────────────
  AnimationInterface anim("animation/smart_urban.xml");
  anim.SetMaxPktsPerTraceFile(500000);

  // Couleurs par type de nœud
  for (uint32_t i = 0; i < gnbNodes.GetN(); i++)
    anim.UpdateNodeColor(gnbNodes.Get(i), 255, 0, 0);    // Rouge = gNB
  for (uint32_t i = 0; i < embbNodes.GetN(); i++)
    anim.UpdateNodeColor(embbNodes.Get(i), 0, 128, 255); // Bleu = eMBB
  for (uint32_t i = 0; i < urllcNodes.GetN(); i++)
    anim.UpdateNodeColor(urllcNodes.Get(i), 0, 255, 0);  // Vert = URLLC
  for (uint32_t i = 0; i < mmtcNodes.GetN(); i++)
    anim.UpdateNodeColor(mmtcNodes.Get(i), 255, 165, 0); // Orange = mMTC

  // ─── 5. Lancer la simulation ─────────────────────────────────────────────
  Simulator::Schedule(Seconds(1.0), &PeriodicLog);
  Simulator::Stop(Seconds(SIM_TIME));
  Simulator::Run();
  Simulator::Destroy();

  // Fermer fichiers CSV
  for (auto& kv : csvFiles) { kv.second->close(); delete kv.second; }

  NS_LOG_INFO("Simulation terminée. Résultats dans results/");
  return 0;
}
