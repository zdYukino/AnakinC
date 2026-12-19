// Subscriber-only G1 SDK2 preflight. No ROS graph or control services required.
#include <anakin_env/remote_packet.hpp>
#include <unitree/idl/hg/LowState_.hpp>
#include <dds/dds.hpp>

#include <chrono>
#include <cmath>
#include <iostream>
#include <thread>

namespace {
using namespace std::chrono_literals;
using Clock = std::chrono::steady_clock;
using Imu = unitree_hg::msg::dds_::IMUState_;
using LowState = unitree_hg::msg::dds_::LowState_;

bool valid_imu(const Imu& imu) {
  double norm = 0;
  for (float value : imu.quaternion()) norm += value * value;
  for (float value : imu.gyroscope())
    if (!std::isfinite(value)) return false;
  for (float value : imu.accelerometer())
    if (!std::isfinite(value)) return false;
  return std::abs(norm - 1) <= .001;
}

struct Observations {
  Clock::time_point first{}, last{}, secondary{};
  uint32_t tick = 0;
  unsigned count = 0;
  bool remote = false;
  const char* failure = nullptr;

  void observe(const LowState& state) {
    if (failure) return;
    if (state.mode_machine() != 5) {
      failure = "expected G1 canonical29 machine mode 5";
      return;
    }
    for (size_t i = 0; i < 29; ++i) {
      const auto& motor = state.motor_state()[i];
      if (!std::isfinite(motor.q()) || !std::isfinite(motor.dq()) || !std::isfinite(motor.tau_est()))
        failure = "nonfinite joint feedback";
    }
    if (!valid_imu(state.imu_state())) failure = "invalid pelvis IMU";
    if (count && state.tick() < tick) failure = "tick rollback";
    if (failure || (count && state.tick() == tick)) return;
    tick = state.tick();
    remote = anakin::env::valid_remote_packet(state.wireless_remote());
    last = Clock::now();
    if (++count == 1) first = last;
  }

  int report() const {
    const auto now = Clock::now();
    if (failure || count < 2 || now - last > 250ms || last <= first) {
      std::cerr << "[FAIL] rt/lowstate: "
                << (failure ? failure : "missing, stale or frozen tick") << '\n';
      return 1;
    }
    const auto seconds = std::chrono::duration<double>(last - first).count();
    std::cout << "[PASS] rt/lowstate: " << count << " unique ticks, "
              << (count - 1) / seconds << " Hz, 29 joints, pelvis IMU\n"
              << (remote ? "[PASS] Remote packet valid\n" : "[WARN] Remote packet unavailable\n")
              << (now - secondary <= 250ms ? "[PASS] rt/secondary_imu\n"
                                           : "[WARN] rt/secondary_imu unavailable or invalid\n");
    return 0;
  }
};
}  // namespace

int main(int argc, char** argv) try {
  if (argc != 2) return 2;
  std::cout << "DDS Domain 0, interface " << argv[1] << std::endl;
  // Poll synchronously so no subscriber callback can race teardown.
  dds::domain::DomainParticipant participant(0);
  dds::sub::Subscriber subscriber(participant);
  dds::topic::Topic<Imu> imu_topic(participant, "rt/secondary_imu");
  dds::topic::Topic<LowState> state_topic(participant, "rt/lowstate");
  auto qos = subscriber.default_datareader_qos();
  qos << dds::core::policy::History::KeepLast(16);
  dds::sub::DataReader<Imu> secondary(subscriber, imu_topic, qos);
  dds::sub::DataReader<LowState> low(subscriber, state_topic, qos);
  Observations data;
  const auto discovery = Clock::now() + 5s;
  while (!data.failure && Clock::now() < (data.count ? data.first + 2s : discovery)) {
    for (const auto& sample : secondary.take())
      if (sample.info().valid() && valid_imu(sample.data())) data.secondary = Clock::now();
    for (const auto& sample : low.take())
      if (sample.info().valid()) data.observe(sample.data());
    std::this_thread::sleep_for(500us);
  }
  return data.report();
} catch (const std::exception& error) {
  std::cerr << "[FAIL] DDS: " << error.what() << '\n';
  return 1;
}
