// Minimal standalone Linux/x86-64 paceval demo, no SDK headers needed.
// g++ -O2 -std=c++17 example.cpp -ldl -o example
#include <dlfcn.h>
#include <array>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <stdexcept>
#include <string>
using H=void*;
template<class T>T load(void* lib,const char* name){auto p=dlsym(lib,name);if(!p)throw std::runtime_error(name);return reinterpret_cast<T>(p);}
int main(int argc,char**argv){
 if(argc!=2){std::cerr<<"Usage: ./example /path/to/paceval.so\n";return 2;}
 void* lib=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!lib){std::cerr<<dlerror()<<'\n';return 1;}
 auto init=load<bool(*)(const char*)>(lib,"pacevalLibrary_Initialize");
 auto create=load<H(*)(const char*,unsigned long,const char*,bool,void*)>(lib,"pacevalLibrary_CreateComputation");
 auto err=load<bool(*)(H)>(lib,"pacevalLibrary_GetIsError");
 auto batch=load<bool(*)(H*,unsigned long,double*,unsigned long,double*,double*,double*,int*)>(lib,"pacevalLibrary_dGetMultipleComputationsResultsExt");
 auto del=load<bool(*)(H)>(lib,"pacevalLibrary_DeleteComputation");
 auto freeLib=load<bool(*)()>(lib,"pacevalLibrary_Free");
 if(!init(nullptr)){dlclose(lib);return 1;}
 // c = candidate sign; d = signed sum of observations; lo/hi = reliability endpoints.
 // Each score is P(candidate correct) at one endpoint.
 std::array<H,2> hs{}; int rc=0;
 try {
  hs[0]=create("1/(1+exp(-c*d*ln(lo/(1-lo))))",4,"c d lo hi",false,nullptr);
  hs[1]=create("1/(1+exp(-c*d*ln(hi/(1-hi))))",4,"c d lo hi",false,nullptr);
  for(auto h:hs)if(!h||err(h))throw std::runtime_error("formula error");
  std::array<double,12> x{1,0,.70,.90, 1,-3,.70,.90, 1,3,.75,.90};
  std::array<double,6> r{};std::array<int,6> errors{};
  if(batch(hs.data(),2,x.data(),3,r.data(),nullptr,nullptr,errors.data()))throw std::runtime_error("batch error");
  const char* names[]={"no evidence","contradictory evidence","supporting evidence"};
  for(int i=0;i<3;i++){
   if(errors[i]||errors[i+3]||!std::isfinite(r[i])||!std::isfinite(r[i+3]))throw std::runtime_error("invalid result");
   double lower=std::min(r[i],r[i+3]);
   const double expected[]={.5,1.0/730,27.0/28};
   if(std::abs(lower-expected[i])>1e-10)throw std::runtime_error("reference mismatch");
   std::cout<<names[i]<<": model confidence=0.99; evidence lower bound="<<std::setprecision(8)<<lower<<"; "<<(lower>=.90?"ANSWER":"INVESTIGATE / ABSTAIN")<<'\n';
  }
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';rc=1;}
 for(auto h:hs)if(h)del(h);freeLib();dlclose(lib);return rc;
}
