########################################################################
#
# Copyright 2025 IHP PDK Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
########################################################################
__version__ = '$Revision: #3 $'

from cni.dlo import *
from .thermal import *
from .geometry import *
from .utility_functions import *
#import numpy as np
import math
class LDMOS_NLD21(DloGen):

    @classmethod
    def defineParamSpecs(cls, specs):
        techparams=specs.tech.getTechParams()
        model='sg13_LDMOS'
        CDFVersion = techparams['CDFVersion']
        defW       = '3.74u'#techparams['LDMOS_defW']
        defNx      = '1' #techparams['LDMOS_defNG']
        defNy      = '1' #
        defRF      = '0' # RF Mode
        defCorn    = '1'
#ifdef klayout
        specs('model', model, 'Model name')
        specs('w', defW, 'Width')
        specs('Nx', defNx, 'Number of Gates in x array')
        specs('Ny', defNy, 'Number of Gates in y array')
        specs('Corner_int', defCorn, 'Switch the NExt Layer corners ON/OFF= 1/0')
        specs('RF', defRF, 'Switch the RF mode= 1/0')

#else
        specs('cdf_version', CDFVersion, 'CDF Version')
        specs('Display', 'Selected', 'Display', ChoiceConstraint(['All', 'Selected']))
        specs('model', model, 'Model name')
        specs('w', defW, 'Width')
        specs('Nx', defNx, 'Number of Gates in x array')
        specs('Ny', defNy, 'Number of Gates in y array')
        specs('RF', defRF, 'Switch the RF mode= 1/0')
        specs('Corner_int', defCorn, 'Switch the NExt Layer corners ON/OFF= 1/0')
#endif
    def setupParams(self, params):
        # process parameter value enters by useres
        self.w  = Numeric(params['w'])*1e6
        self.l  = 0.5 # A fixed device channel length
        self.Nx = int(params['Nx'])
        self.Ny = int(params['Ny'])
        self.RF = int(params['RF'])
        self.Corn = int(params['Corner_int'])
        self.wmin = 1.1 #Minimum allowed width in um
        self.wmax = 10 #Maximum allowed width in um

    def genLayout(self):
         w=self.w
         wmin=self.wmin
         wmax=self.wmax
         Nx=self.Nx
         Ny=self.Ny
         RF=self.RF
         Corn=self.Corn
         l=self.l
         techparams      = self.tech.getTechParams()
         self.techparams = techparams
         self.epsilon    = techparams['epsilon1']
         Cell = self.__class__.__name__
         #*************************************************************************
         #*
         #* Cell Properties
         #*
         #************************************************************************

         dbReplaceProp(self, 'ivCellType', 'graphic')
         dbReplaceProp(self, 'viewSubType', 'maskLayoutParamCell')
         dbReplaceProp(self, 'instNamePrefix', 'M')
         dbReplaceProp(self, 'function', 'transistor')
         dbReplaceProp(self, 'pcellVersion', '$Revision: 1.0 $')
         dbReplaceProp(self, 'pin#', 5)
         #*************************************************************************
         #*
         #* Layer Definitions
         #*
         #************************************************************************
         metal1_layer = Layer('Metal1','drawing')
         metal1_layer_pin = Layer('Metal1', 'pin')
         metal2_layer_drawing=Layer('Metal2','drawing')
         metal3_layer_drawing=Layer('Metal3','drawing')
         metal4_layer_drawing=Layer('Metal4','drawing')
         metal5_layer_drawing=Layer('Metal5','drawing')
         activ_layer = Layer('Activ', 'drawing')
         via1_layer=Layer('Via1','drawing')
         via2_layer=Layer('Via2','drawing')
         via3_layer=Layer('Via3','drawing')
         via4_layer=Layer('Via4','drawing')
         poly_layer = Layer('GatPoly', 'drawing')
         poly_layer_pin = Layer('GatPoly', 'pin')
         nbulay_block=Layer('nBuLay','block')
         nbulay_drawing=Layer('nBuLay','drawing')
         P_Well=Layer('PWell','block')
         N_Well_drawing=Layer('NWell','drawing')
         nSD_layer_drawing=Layer('nSD','drawing')
         nSD_layer_block=Layer('nSD', 'block')
         pSD_layer_drawing=Layer('pSD','drawing')
         salBlock_layer=Layer('SalBlock', 'drawing')
         Cont_Layer=Layer('Cont', 'drawing')
         text_layer_drawing=Layer('TEXT','drawing')
         EXTBlock_layer=Layer('EXTBlock','drawing')
         redbulay=Layer('RedBuLay','drawing')
         PLDB_Layer=Layer('PLDB','drawing')
         Next_layer=Layer('NExt','drawing')
         INLDPWL_layer=Layer('INLDPWL','drawing')
         #*************************************************************************
         #*
         #* Generic Design Rule Definitions
         #*
         #************************************************************************
         epsilon = techparams['epsilon1']
         endcap = techparams['M1_c1']
         cont_size = techparams['Cnt_a']
         cont_dist = techparams['Cnt_b']
         cont_Activ_overRec = techparams['Cnt_c']
         cont_metal1_over = 0.07 #techparams['M1_c']
         gatpoly_Activ_over = techparams['Gat_c']
         gatpoly_cont_dist = techparams['Cnt_f']
         smallw_gatpoly_cont_dist = cont_Activ_overRec+techparams['Gat_d']
         contActMin = 2*cont_Activ_overRec+cont_size
         dbReplaceProp(self, 'pin#', 5)
         w = GridFix(w)
         l = GridFix(l)
         #*************************************************************************
         #*
         #* Main body of code
         #*
         #************************************************************************
         if endcap<cont_metal1_over:
             endcap=cont_metal1_over
         if w<contActMin-epsilon:
             gatepoly_cont_dist=smallw_cont_dist
         
         if w < wmin-self.epsilon :
            hiGetAttention()
            print('Warning message: the width is smaller than the minimum allowed limit wmin Width < '+str(wmin))
            w = wmin
         if w > wmax :
            hiGetAttention()
            print('Warning message: the width exceeds the maximum allowed limit wmax Width > '+str(wmax))
            w = wmax
         xoffset_active=0.0
         xdiff_beg=1.46
         ydiff_beg=3.88
         Ld=2.5
         Lg=0.47
         act_offset=0.52
         ydiff_end=4.38
         drain_offset=0.34
         source_offset=7.37
         xbeg_polycont=xdiff_beg+0.35 #3.21
         xend_polycont=xbeg_polycont+0.3 #3.51
         poly_width=0.47
         xbeg_poly=xdiff_beg+0.24 #1.7
         xend_poly=xbeg_poly+poly_width #3.54
         ybeg_poly=2.48
         ybeg_polycont=ybeg_poly
         yend_polycont=ybeg_polycont+0.33
         ybeg_temp=ybeg_poly+0.29 #3.41
         ybeg_temp1_poly=ybeg_poly+0.41 #3.43
         yend_temp1_poly=ybeg_temp1_poly+0.59 #3.9
         print("the cont size is: %s", cont_size)
         polycont_thick=0.13
         
         xbeg_salblock=0.52
         xend_salblock=9.7389
         ybeg_salblock=0.52
         xbeg_redbulay=0.21
         xend_redbulay=9.75
         pwell_offset=1.86
         stepX=xend_redbulay-xbeg_redbulay-0.4
         ybeg_temp2_poly=ybeg_poly+(yend_polycont-ybeg_polycont)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.28 #5.2
         yend_temp2_poly= ybeg_poly+(yend_polycont-ybeg_polycont)+w+2*(yend_temp1_poly-ybeg_temp1_poly)+0.28 #5.7
         yend_temp=ybeg_poly+(yend_polycont-ybeg_polycont)+(yend_temp2_poly-ybeg_temp2_poly)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.28 #5.68
         yend_poly=ybeg_poly+2*(yend_polycont-ybeg_polycont)+(yend_temp2_poly-ybeg_temp2_poly)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.36 #5.98
         yend_salblock=yend_poly+1.95
         xanz=fix((w-2*cont_Activ_overRec+cont_dist)/(cont_size+cont_dist)+epsilon)
         w1=xanz*(cont_size+cont_dist)-cont_dist+cont_Activ_overRec
         xoffset=(w-w1)/2
         xoffset=GridFix(xoffset)
         diffoffset=0
         redbulay_offset=0.64
         nbulay_offset=0.84
         ybeg_pwell=ybeg_poly-pwell_offset
         yend_pwell=yend_poly+pwell_offset
         ybeg_redbulay=ybeg_pwell-act_offset-redbulay_offset+0.03
         yend_redbulay=yend_pwell+act_offset+redbulay_offset+0.03
         stepY=yend_redbulay-ybeg_redbulay-1.82-4.72
         nbulay_width=1
         if w<contActMin:
             xoffset=0
             diffoffset=(contActMin-w)/2
             diffoffset=Snap(diffoffset)
         lcon=w-2*cont_Activ_overRec
         distc=cont_size+cont_dist
         ncont=fix((w-2*cont_Activ_overRec+cont_dist)/(cont_size+cont_dist)+epsilon)
         if zerop(ncont):
            ncont=1
            
         diff_cont_offset = GridFix((w-2*cont_Activ_overRec-ncont*cont_size-(ncont-1)*cont_dist)/2)
         xbeg=0
         # draw the cont row
         for yindex in range(int(math.floor(Ny))):
            for xindex in range(int(math.floor(Nx))):
                xcont_beg = xdiff_beg+cont_Activ_overRec
                ycont_beg =ybeg_poly+(yend_polycont-ybeg_polycont)+(yend_temp1_poly-ybeg_temp1_poly) #ydiff_beg+cont_Activ_overRec      
                ycont_cnt = ycont_beg+diffoffset+diff_cont_offset
                xcont_end = xcont_beg+cont_size
                SDcont_offset=0.7
                # calculate bot and top cont position
                yMet1 = ycont_cnt-endcap+0.5;#SDcont_offset #0.2
                yMet2 = ycont_cnt+w +0.28 #cont_size +(ncont-1)*distc #+endcap
                contactArray(self, 0, Cont_Layer, xcont_beg+xindex*stepX-0.155, yMet1+yindex*stepY-0.08, xcont_end+xindex*stepX-0.105, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, xcont_beg+source_offset+xindex*stepX-0.2, yMet1+yindex*stepY-0.08, xcont_end+source_offset+xindex*stepX-0.2, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34))
                contactArray(self, 0, via1_layer, xcont_beg+xindex*stepX-0.135, yMet1+yindex*stepY-0.135, xcont_end+xindex*stepX-0.055, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                contactArray(self, 0, via1_layer, xcont_beg+source_offset+xindex*stepX-0.25, yMet1+yindex*stepY-0.135, xcont_end+source_offset+xindex*stepX-0.22, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34))
                if xindex==0 and yindex==0:
                	MkPin(self, 'S', 3, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34), metal1_layer_pin)
                #MkPin(self, 'S', 3, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34), metal1_layer_pin)
                if Ny>1 or Nx>1:
                	
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34))
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.2, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.13, yMet2+yindex*stepY-SDcont_offset+0.34))
                	
                	contactArray(self, 0, via2_layer, xcont_beg+xindex*stepX-0.15, yMet1+yindex*stepY-0.145, xcont_end+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.355, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via2_layer, xcont_beg+source_offset+xindex*stepX-0.25+0.015, yMet1+yindex*stepY-0.145, xcont_end+source_offset+xindex*stepX-0.22+0.015, yMet2+yindex*stepY-SDcont_offset+0.355, 0, cont_Activ_overRec, 0.19, 0.22)

                Scont_Rect1=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.14, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.34))
                Scont_Rect2=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.26, yMet1+yindex*stepY-0.11, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.19, yMet2+yindex*stepY-SDcont_offset+0.34))
                
                #*****************************************************************
                #                     Drain Contact
                #******************************************************************
                # draw the cont row
                xcont_beg_d = xdiff_beg+cont_Activ_overRec+l+Ld+Lg
                ycont_beg = ydiff_beg+cont_Activ_overRec
                ycont_cnt = ycont_beg+diffoffset+diff_cont_offset
                xcont_end_d = xcont_beg_d+cont_size

                # draw contacts
                # LI and Metall
                contactArray(self, 0, Cont_Layer, xcont_beg_d+xindex*stepX-0.12, yMet1+yindex*stepY-0.08, xcont_end_d+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, xcont_beg_d+drain_offset+xindex*stepX-0.12, yMet1+yindex*stepY-0.08, xcont_end_d+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, cont_size, cont_dist)

                Dcont_Rect1=dbCreateRect(self, metal1_layer, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.13, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.34))
                if xindex==0 and yindex==0:
                	MkPin(self, 'D', 1, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34), metal1_layer_pin)
                dbCreateRect(self, metal1_layer, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.13, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                contactArray(self, 0, via1_layer, xcont_beg_d+xindex*stepX-0.17, yMet1+yindex*stepY-0.135, xcont_end_d+xindex*stepX-0.14, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                contactArray(self, 0, via1_layer, xcont_beg_d+drain_offset+xindex*stepX-0.1, yMet1+yindex*stepY-0.135, xcont_end_d+drain_offset+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                if Ny>1 or Nx>1:
                	
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.13, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.34))
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                	dbCreateRect(self, metal4_layer_drawing, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                	dbCreateRect(self, metal5_layer_drawing, Box(xcont_beg_d-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.11, xcont_end_d+cont_metal1_over+drain_offset+xindex*stepX-0.12, yMet2+yindex*stepY-SDcont_offset+0.34))
                	
                	contactArray(self, 0, via2_layer, xcont_beg_d+xindex*stepX-0.17, yMet1+yindex*stepY-0.135, xcont_end_d+xindex*stepX-0.14, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via2_layer, xcont_beg_d+drain_offset+xindex*stepX-0.1, yMet1+yindex*stepY-0.135, xcont_end_d+drain_offset+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via3_layer, xcont_beg_d+xindex*stepX-0.17, yMet1+yindex*stepY-0.135, xcont_end_d+xindex*stepX-0.14, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via3_layer, xcont_beg_d+drain_offset+xindex*stepX-0.1, yMet1+yindex*stepY-0.135, xcont_end_d+drain_offset+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via4_layer, xcont_beg_d+xindex*stepX-0.17, yMet1+yindex*stepY-0.135, xcont_end_d+xindex*stepX-0.14, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via4_layer, xcont_beg_d+drain_offset+xindex*stepX-0.1, yMet1+yindex*stepY-0.135, xcont_end_d+drain_offset+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.365, 0, cont_Activ_overRec, 0.19, 0.22)
                #********************************************************************
                #                Gate Contact
                #********************************************************************
                ymet2_offset=0.12
                cont_lay_yoffset=0.31 
                contactArray(self, 0, Cont_Layer, xbeg_polycont+xindex*stepX-0.025, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.12, xend_polycont+xindex*stepX-0.025, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY, 0, cont_Activ_overRec, cont_size, 0.6*(yend_temp-ybeg_temp))
                contactArray(self, 0, via1_layer, xbeg_polycont+xindex*stepX-0.025, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.025, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xbeg_polycont+xindex*stepX-0.025, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.025, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	contactArray(self, 0, via3_layer, xbeg_polycont+xindex*stepX-0.025, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.025, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                #contactArray(self, 0, via4_layer, xbeg_polycont+xindex*stepX-0.025, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+xindex*stepX-0.025, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                gate_cont_rect1=Rect(metal1_layer, Box(xbeg_polycont+xindex*stepX-0.025, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.025,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal1_layer, Box(xbeg_polycont+xindex*stepX-0.025,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.025,yend_temp+yindex*stepY+0.01))
                gate_cont_1=dbLayerXor( metal1_layer, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal4_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.025,yend_poly+yindex*stepY-0.1))
                	gate_cont_rect2=Rect(metal4_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.025,yend_temp+yindex*stepY+0.01))
                	gate_cont_1=dbLayerXor( metal4_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                gate_cont_rect1=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.025,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.025,yend_temp+yindex*stepY+0.01))
                gate_cont_1=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
         
                gate_cont_rect1=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025, ybeg_poly-ymet2_offset+yindex*stepY+0.17, xend_polycont+xindex*stepX-0.025,yend_poly+ymet2_offset+yindex*stepY-0.17))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+xindex*stepX-0.025,yend_temp-ymet2_offset+yindex*stepY-0.02))
                gate_cont_1=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #**************************************************************************************
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025, ybeg_poly+yindex*stepY+0.1, xend_polycont+xindex*stepX-0.025,yend_poly+yindex*stepY-0.1))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025,ybeg_temp+yindex*stepY+0.11,xend_polycont+xindex*stepX-0.025,yend_temp+yindex*stepY+0.01))
                	gate_cont_1=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
         
                	gate_cont_rect1=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025, ybeg_poly-ymet2_offset+yindex*stepY+0.17, xend_polycont+xindex*stepX-0.025,yend_poly+ymet2_offset+yindex*stepY-0.17))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX-0.025,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+xindex*stepX-0.025,yend_temp-ymet2_offset+yindex*stepY-0.02))
                	gate_cont_1=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                contactArray(self, 0, Cont_Layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.12, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY, 0, cont_Activ_overRec, cont_size, 0.6*(yend_temp-ybeg_temp))
                contactArray(self, 0, via1_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	contactArray(self, 0, via3_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.105, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.015, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	
                gate_cont_rect1=Rect(metal1_layer,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal1_layer, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.085,yend_temp+yindex*stepY+0.01))
                gate_cont_2=dbLayerXor(metal1_layer, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal4_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,yend_poly+yindex*stepY-0.1))
                	gate_cont_rect2=Rect(metal4_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.085,yend_temp+yindex*stepY+0.01))
                	gate_cont_2=dbLayerXor(metal4_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #********************************************************************************************
                gate_cont_rect1=Rect(metal2_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.085,yend_poly+yindex*stepY-0.1))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.085,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg)+xindex*stepX +drain_offset+0.085,yend_temp+yindex*stepY+0.01))
                gate_cont_2=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
         
                gate_cont_rect1=Rect(metal2_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_poly-ymet2_offset+yindex*stepY+0.17,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,yend_poly+ymet2_offset+yindex*stepY-0.17))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.085,yend_temp-ymet2_offset+yindex*stepY-0.02))
                gate_cont_2=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #*****************************************************************
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal3_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_poly+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.085,yend_poly+yindex*stepY-0.1))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.085,ybeg_temp+yindex*stepY+0.11,xend_polycont+2*(Ld+Lg)+xindex*stepX +drain_offset+0.085,yend_temp+yindex*stepY+0.01))
                	gate_cont_2=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
         
                	gate_cont_rect1=Rect(metal3_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_poly-ymet2_offset+yindex*stepY+0.17,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,yend_poly+ymet2_offset+yindex*stepY-0.17))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.085,ybeg_temp+ymet2_offset+yindex*stepY+0.14,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.085,yend_temp-ymet2_offset+yindex*stepY-0.02))
                	gate_cont_2=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #**************************************************************
                #
                #     Gate Poly1
                #
                #***************************************************************
                if Ny>1:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly+yindex*stepY+0.09,xend_poly+xindex*stepX,yend_poly+yindex*stepY-0.09))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX, ybeg_temp1_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX,ybeg_temp2_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly1=dbLayerXor(poly_layer, temp,polyRect3)
                	if yindex==0:
                		Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly+yindex*stepY,xend_poly+xindex*stepX,ybeg_poly+yindex*stepY+0.09))
                	elif yindex==Ny-1:
                		Rect(poly_layer, Box(xbeg_poly+xindex*stepX,yend_poly+yindex*stepY-0.09,xend_poly+xindex*stepX,yend_poly+yindex*stepY))
                
                else:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly+yindex*stepY,xend_poly+xindex*stepX,yend_poly+yindex*stepY))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX, ybeg_temp1_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX,ybeg_temp2_poly+yindex*stepY,xend_poly+xindex*stepX,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly1=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(temp)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                if xindex==0 and yindex==0:
                	MkPin(self, 'G', 2, Box(xbeg_poly+xindex*stepX,yend_temp1_poly+yindex*stepY,xend_poly+xindex*stepX,ybeg_temp2_poly+yindex*stepY), poly_layer_pin)
                #*************************************************************
                #
                #         Gate Poly2
                #  
                #*************************************************************
                poly2_xoffset=0.11
                if Ny>1:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY+0.09,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY-0.09))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset, ybeg_temp1_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_temp2_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly2=dbLayerXor(poly_layer, temp,polyRect3)
                	if yindex==0:
                		Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY+0.09))
                	elif yindex==Ny-1:
                		Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY-0.09,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY))
                else:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+yindex*stepY))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset, ybeg_temp1_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp1_poly+yindex*stepY))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_temp2_poly+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp2_poly+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly2=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                dbDeleteObject(temp)
                
                #*********************************************************************
                #                     salBlock 
                #
                #*************************************************************
                if Ny>1 or Nx>1:
                	salblockRect1=dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.2, ybeg_salblock+yindex*stepY+1.95, xend_salblock+xindex*stepX+0.001-0.2, yend_salblock+yindex*stepY+0.01-1.95))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock, ybeg_salblock, xbeg_salblock+0.2, yend_salblock+(Ny-1)*stepY+0.01))
                	dbCreateRect(self, salBlock_layer, Box(xend_salblock+(Nx-1)*stepX+0.001-0.2, ybeg_salblock, xend_salblock+(Nx-1)*stepX+0.001, yend_salblock+(Ny-1)*stepY+0.01))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.2, ybeg_salblock, xend_salblock+xindex*stepX+0.001-0.2, ybeg_salblock+1.95))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.2, yend_salblock+(Ny-1)*stepY-1.94, xend_salblock+xindex*stepX+0.001-0.2, yend_salblock+(Ny-1)*stepY+0.01))
                else:
                	salblockRect1=dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX, ybeg_salblock+yindex*stepY, xend_salblock+xindex*stepX+0.001, yend_salblock+yindex*stepY+0.01))
                polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX-0.01,ybeg_poly-0.01+yindex*stepY,xend_poly+xindex*stepX+0.01,yend_poly+0.01+yindex*stepY))
                polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX+0.01, ybeg_temp1_poly+0.01+yindex*stepY,xend_poly+xindex*stepX+0.01,yend_temp1_poly+yindex*stepY+0.08))
                polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX+0.01,ybeg_temp2_poly+yindex*stepY-0.08,xend_poly+xindex*stepX+0.01,yend_temp2_poly-0.01+yindex*stepY))
                temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                poly1_sal=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(temp)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                
                poly2_xoffset=0.11
                polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01,ybeg_poly-0.01+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01,yend_poly+0.01+yindex*stepY))
                polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01, ybeg_temp1_poly+0.01+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset-0.01,yend_temp1_poly+yindex*stepY+0.08))
                polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01,ybeg_temp2_poly+yindex*stepY-0.08,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset-0.01,yend_temp2_poly-0.01+yindex*stepY))
                temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                poly2_sal=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                dbDeleteObject(temp)
                
                temp1=dbLayerXor(salBlock_layer, salblockRect1,Scont_Rect1)
                dbDeleteObject(salblockRect1)
                temp2=dbLayerXor(salBlock_layer, temp1,Scont_Rect2)
                dbDeleteObject(temp1)
                temp3=dbLayerXor(salBlock_layer, temp2,Dcont_Rect1)
                dbDeleteObject(temp2)
                #temp4=dbLayerXor(salBlock_layer, temp3,Dcont_Rect2)
                #dbDeleteObject(temp3)
                temp5=dbLayerXor(salBlock_layer, temp3,poly1_sal)
                dbDeleteObject(temp3)
                salblockRect=dbLayerXor(salBlock_layer, temp5,poly2_sal)
                dbDeleteObject(temp5)
                dbDeleteObject(Scont_Rect1)
                dbDeleteObject(Dcont_Rect1)
                dbDeleteObject(Scont_Rect2)
                dbDeleteObject(poly1_sal)
                dbDeleteObject(poly2_sal)
                dbCreateRect(self, salBlock_layer, Box(xbeg_poly+xindex*stepX-0.09, yMet1+yindex*stepY-0.11, xbeg_poly+xindex*stepX-0.01, yMet1+yindex*stepY-0.03))
                dbCreateRect(self, salBlock_layer, Box(xbeg_poly+xindex*stepX-0.09, yMet2+yindex*stepY-SDcont_offset+0.26, xbeg_poly+xindex*stepX-0.01, yMet2+yindex*stepY-SDcont_offset+0.34))
                dbCreateRect(self, salBlock_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01, yMet1+yindex*stepY-0.11, xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.09, yMet1+yindex*stepY-0.03))
                dbCreateRect(self, salBlock_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01, yMet2+yindex*stepY-SDcont_offset+0.26, xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.09, yMet2+yindex*stepY-SDcont_offset+0.34))
                
                # *********************PWell**************************************
                pwell_block_width=6.54
                xbeg_pwell= xbeg_poly+0.5*(xend_poly-xbeg_poly)+xindex*stepX-0.075 #3.26+xindex*stepX
                xend_pwell=xbeg_poly+0.5*(xend_poly-xbeg_poly)+xindex*stepX+pwell_block_width-0.075#6.2+xindex*stepX
                NLDD_offset=0.20
                xbeg_NLDD=1.92+xindex*stepX
                xend_NLDD=8.34+xindex*stepX
                ybeg_NLDD=yend_temp1_poly+yindex*stepY+0.1 #yMet1 -NLDD_offset-0.14
                yend_NLDD=ybeg_temp2_poly+yindex*stepY-0.1 #yMet2 -NLDD_offset#+0.16
                Next_width=0.83
                xbeg_Next1=1.12+xindex*stepX
                xend_Next1=xbeg_Next1+Next_width
                xbeg_Next2=xend_NLDD-0.03
                xend_Next2=xbeg_Next2+Next_width
                nSD_draw_width=0.88
                dbCreateRect(self, P_Well, Box(xbeg_pwell,ybeg_pwell+yindex*stepY, xend_pwell,yend_pwell+yindex*stepY))
                dbCreateRect(self, PLDB_Layer, Box(xbeg_NLDD, ybeg_NLDD, xend_NLDD, yend_NLDD))
                dbCreateRect(self, Next_layer, Box(xbeg_Next1, ybeg_NLDD, xend_Next1,yend_NLDD))
                dbCreateRect(self, Next_layer, Box(xbeg_Next2, ybeg_NLDD, xend_Next2,yend_NLDD))
                dbCreateRect(self, nSD_layer_drawing, Box(xbeg_Next1+0.1, ybeg_NLDD+0.1, xbeg_Next1+0.1+nSD_draw_width,yend_NLDD-0.1))
                dbCreateRect(self, nSD_layer_drawing, Box(4.7+xindex*stepX, ybeg_NLDD+0.05, 5.56+xindex*stepX,yend_NLDD-0.05))
                dbCreateRect(self, nSD_layer_drawing, Box(xend_Next2-0.1-nSD_draw_width, ybeg_NLDD+0.1, xend_Next2-0.1,yend_NLDD-0.1))
                if Corn==1:
                	dbCreateRect(self, Next_layer, Box(xbeg_Next1-0.07, ybeg_NLDD-0.07, xbeg_Next1+0.125, ybeg_NLDD+0.125))
                	dbCreateRect(self, Next_layer, Box(xbeg_Next1-0.07,yend_NLDD-0.125, xbeg_Next1+0.125,yend_NLDD+0.07))
                	dbCreateRect(self, Next_layer, Box(xend_Next2-0.125, ybeg_NLDD-0.07, xend_Next2+0.07, ybeg_NLDD+0.125))
                	dbCreateRect(self, Next_layer, Box(xend_Next2-0.125,yend_NLDD-0.125, xend_Next2+0.07,yend_NLDD+0.07))
                #********************************************************************
                #
                #                       Active Layer
                #
                #****************************************************************
                #xbeg_act=0.1 #+xoffset_active
                #xend_act=10.16 #+xoffset_active
                #xbeg_act_hole1=1.63+xindex*stepX
                #xend_act_hole1=xbeg_act_hole1+0.61
                #ybeg_act_hole1=2.41+yindex*stepY
                #yend_act_hole1=ybeg_act_hole1+0.54
                #act_full=Rect(activ_layer, Box(xbeg_act+xindex*stepX,ybeg_pwell-act_offset+yindex*stepY, xend_act+xindex*stepX,yend_pwell+act_offset+yindex*stepY))
                #act_hole1=Rect(activ_layer, Box(xbeg_act_hole1, ybeg_act_hole1, xend_act_hole1, yend_act_hole1))
                #act_hole2=Rect(activ_layer, Box(xbeg_act_hole1+6.39, ybeg_act_hole1, xend_act_hole1+6.39, yend_act_hole1))
                #act_hole3=Rect(activ_layer, Box(xbeg_act_hole1, yend_pwell-2.33+yindex*stepY, xend_act_hole1, yend_pwell-1.79+yindex*stepY))
                #act_hole4=Rect(activ_layer, Box(xbeg_act_hole1+6.39, yend_pwell-2.33+yindex*stepY, xend_act_hole1+6.39, yend_pwell-1.79+yindex*stepY))

                #----------------------------------------------------------------------new_logic-----------------
                # ---------------- Active Layer ----------------
                #
                # Adjacent rows overlap by ~5.26 in Y AND each row's upper hole
                # overlaps with the next row's lower hole by ~0.52. XOR-ing them
                # individually causes double-cancellation (re-fills the region).
                # Fix: collect ALL raw hole intervals, merge overlapping ones into
                # a union, then XOR the union once against one global active rect.
                # Done outside the loop below.

                xbeg_act = 0.1
                xend_act = 10.16
                act_x_shift = -0.15

                act_hole_w = 0.61
                if yindex == 0:
                    lower_h = 0.54
                    upper_h = 0.44
                elif yindex == Ny - 1:
                    lower_h = 0.44
                    upper_h = 0.54
                else:
                    lower_h = 0.44
                    upper_h = 0.44

                act_y1_row = ybeg_pwell - act_offset + yindex * stepY - 1.245
                act_y2_row = yend_pwell + act_offset + yindex * stepY - 1.245

                hL_x1 = 1.63 + act_x_shift + xindex * stepX
                hL_x2 = hL_x1 + act_hole_w
                hR_x1 = hL_x1 + 6.39
                hR_x2 = hR_x1 + act_hole_w

                if yindex == 0:
                    lower_offset = 2.31
                else:
                    lower_offset = 2.41

                if yindex == Ny - 1:
                    upper_offset = 2.31
                else:
                    upper_offset = 2.41

                lower_y1 = act_y1_row + lower_offset
                lower_y2 = lower_y1 + lower_h
                upper_y2 = act_y2_row - upper_offset
                upper_y1 = upper_y2 - upper_h

                # Accumulate raw hole Y intervals per (xindex, x-span)
                if not hasattr(self, '_act_holes'):
                    self._act_holes = {}
                for (hx1, hx2) in [(hL_x1, hL_x2), (hR_x1, hR_x2)]:
                    key = (xindex, round(hx1, 6), round(hx2, 6))
                    if key not in self._act_holes:
                        self._act_holes[key] = []
                    self._act_holes[key].append((lower_y1, lower_y2))
                    self._act_holes[key].append((upper_y1, upper_y2))

# ---------------- End Active Layer ----------------
                             
                                #-----------------------------------------------------------------------------new-logic ends---------------------------
                #temp1=dbLayerXor(activ_layer, act_full,act_hole1)
                #temp2=dbLayerXor(activ_layer, temp1,act_hole2)
                #temp3=dbLayerXor(activ_layer, temp2,act_hole3)
                #active_region=dbLayerXor(activ_layer, temp3,act_hole4)
                #dbDeleteObject(act_full)
                #dbDeleteObject(act_hole1)
                #dbDeleteObject(act_hole2)
                #dbDeleteObject(act_hole3)
                #dbDeleteObject(act_hole4)
                #dbDeleteObject(temp1)
                #dbDeleteObject(temp2)
                #dbDeleteObject(temp3)
                
                #*********************************************************************
                #                   pSD drawing
                #********************************************************************
                pSD_thick=0.62
                if Ny>1 or Nx>1:
                	if xindex==0:
                		pSD_Rect1=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act+xindex*stepX-0.1,ybeg_pwell-act_offset+yindex*stepY-0.1, xbeg_act+xindex*stepX+pSD_thick-0.1,yend_pwell+act_offset+yindex*stepY+0.1))
                	else:
                		pSD_Rect1=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act+xindex*stepX+0.21,ybeg_pwell-act_offset+yindex*stepY-0.1, xbeg_act+xindex*stepX+pSD_thick-0.11+0.2,yend_pwell+act_offset+yindex*stepY+0.1))
                else:
                	pSD_Rect1=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act+xindex*stepX-0.1,ybeg_pwell-act_offset+yindex*stepY-0.1, xbeg_act+xindex*stepX+pSD_thick-0.1,yend_pwell+act_offset+yindex*stepY+0.1))
                #*********************************************************************
                #                   met1 ring drawing
                #********************************************************************
                met1_thick=0.3
                
                if Ny>1 or Nx>1:
                	contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+0.5, xend_act+(Nx-1)*stepX-0.11, ybeg_pwell-act_offset+3.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, yend_pwell+act_offset+(Ny-1)*stepY-3.4, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+yindex*stepY+3.5, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+yindex*stepY-3.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	if xindex==0:
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+0.6, xbeg_act+xindex*stepX+met1_thick+0.11, ybeg_pwell-act_offset+3.63, 0, cont_Activ_overRec, cont_size, cont_dist)
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.11, yend_pwell+act_offset+(Ny-1)*stepY-3.4, xbeg_act+xindex*stepX+met1_thick+0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                		met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.11,ybeg_pwell-act_offset+yindex*stepY+0.11, xbeg_act+xindex*stepX+met1_thick+0.11,yend_pwell+act_offset+yindex*stepY-0.11))
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+yindex*stepY+0.5+3.13, xbeg_act+xindex*stepX+met1_thick+0.11, yend_pwell+act_offset+yindex*stepY-3.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                		
                		
                	
                	else:
                		met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.31,ybeg_pwell-act_offset+yindex*stepY+0.11, xbeg_act+xindex*stepX+met1_thick+0.31,yend_pwell+act_offset+yindex*stepY-0.11))
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.31, ybeg_pwell-act_offset+yindex*stepY+0.5+3.13-0.1, xbeg_act+xindex*stepX+met1_thick+0.31, yend_pwell+act_offset+yindex*stepY-3.5-0.1, 0, cont_Activ_overRec, cont_size, cont_dist)
                		
                		
                	
                else:
                	contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+0.5+0.13, xbeg_act+xindex*stepX+met1_thick+0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+0.6, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+xindex*stepX+0.11,ybeg_pwell-act_offset+yindex*stepY+0.11, xbeg_act+xindex*stepX+met1_thick+0.11,yend_pwell+act_offset+yindex*stepY-0.11))
                	
           
                
         # ======== Active Layer: post-loop drawing ========
         # For each xindex column and each hole x-span:
         #   1. Merge all raw hole Y intervals (union) to eliminate overlap.
         #   2. Draw one global active rect spanning all Ny rows.
         #   3. XOR out each merged hole interval exactly once.
         # This avoids both KLayout rect-merge and XOR double-cancellation.
         xbeg_act = 0.1
         xend_act = 10.16
         act_x_shift = -0.15
         for xindex in range(int(math.floor(Nx))):
             act_x1_g = xbeg_act + act_x_shift + xindex * stepX
             act_x2_g = xend_act + act_x_shift + xindex * stepX
             act_y1_g = ybeg_pwell - act_offset - 1.245
             act_y2_g = yend_pwell + act_offset + (Ny - 1) * stepY - 1.245
             act_global = Rect(activ_layer, Box(act_x1_g, act_y1_g, act_x2_g, act_y2_g))
             current = act_global

             # Collect all hole x-spans for this xindex column
             col_keys = [k for k in self._act_holes if k[0] == xindex]
             for key in col_keys:
                 hx1, hx2 = key[1], key[2]
                 raw = sorted(self._act_holes[key])
                 # Merge overlapping/touching intervals into union
                 merged = []
                 for (a, b) in raw:
                     if merged and a <= merged[-1][1] + 1e-6:
                         merged[-1] = (merged[-1][0], max(merged[-1][1], b))
                     else:
                         merged.append([a, b])
                 # XOR each merged hole once
                 for (hy1, hy2) in merged:
                     hole = Rect(activ_layer, Box(hx1, hy1, hx2, hy2))
                     tmp = dbLayerXor(activ_layer, current, hole)
                     dbDeleteObject(current)
                     dbDeleteObject(hole)
                     current = tmp

         if hasattr(self, '_act_holes'):
             del self._act_holes
         # ======== End Active Layer ========

         pSD_Rect2=dbCreateRect(self,pSD_layer_drawing, Box(xend_act+(Nx-1)*stepX+0.1,ybeg_pwell-act_offset-0.1, xend_act+(Nx-1)*stepX-pSD_thick+0.1,yend_pwell+act_offset+(Ny-1)*stepY+0.1))
         pSD_Rect3=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act-0.1,ybeg_pwell-act_offset-0.1,xend_act+(Nx-1)*stepX+0.1,ybeg_pwell-act_offset+pSD_thick-0.1))
         pSD_Rect4=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act-0.1,yend_pwell+act_offset+(Ny-1)*stepY-pSD_thick+0.1, xend_act+(Nx-1)*stepX+0.1,yend_pwell+act_offset+(Ny-1)*stepY+0.1))
         dbCreateRect(self,metal1_layer, Box(xend_act+(Nx-1)*stepX-met1_thick-0.11,ybeg_pwell-act_offset+0.11, xend_act+(Nx-1)*stepX-0.11,yend_pwell+act_offset+(Ny-1)*stepY-0.11))
         dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,ybeg_pwell-act_offset+met1_thick+0.11, xend_act+(Nx-1)*stepX-0.11,ybeg_pwell-act_offset+0.11))
         dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.11, xend_act+(Nx-1)*stepX-0.11,yend_pwell+act_offset+(Ny-1)*stepY-0.11))
         
         contactArray(self, 0, Cont_Layer, xbeg_act+0.5, yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.11, xend_act+(Nx-1)*stepX-0.5, yend_pwell+act_offset+(Ny-1)*stepY-0.11, cont_Activ_overRec, 0, cont_size, cont_dist)
         cont1=contactArray(self, 0, Cont_Layer, xbeg_act+0.5, ybeg_pwell-act_offset+0.11, xend_act+(Nx-1)*stepX-0.4, ybeg_pwell-act_offset+met1_thick+0.11, cont_Activ_overRec, 0, cont_size, cont_dist)
         
         #dbCreateRect(self, nSD_layer_block, Box(0.0, 0, 10.26+(Nx-1)*stepX, 8.26+(Ny-1)*stepY))
         dbCreateRect(self, nSD_layer_block, Box(0.0, 0, 10.26+(Nx-1)*stepX, yend_pwell+act_offset+(Ny-1)*stepY+0.1))
         dbCreateRect(self, EXTBlock_layer, Box(0.0, 0, 10.26+(Nx-1)*stepX, yend_pwell+act_offset+(Ny-1)*stepY+0.1))
         
         #*****************************************************************************************************************************************
         #                  Backend Metal Contacts
         #*****************************************************************************************************************************************
         
         if Ny>1 or Nx>1:
         	#*************************************Metal1 Contacts*************************************************************************************************
         	if RF==1:
         		dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,ybeg_pwell-act_offset+met1_thick-1.3, xend_act+(Nx-1)*stepX-0.11,ybeg_pwell-act_offset+2))
         		dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-1.61, xend_act+(Nx-1)*stepX-0.11,yend_pwell+act_offset+(Ny-1)*stepY+1.0))
         	#*************************************Metal2 Contact***************************************************************************************************
         	dbCreateRect(self,metal2_layer_drawing, Box(xbeg_act+0.96,ybeg_pwell-act_offset+met1_thick-3.5, xend_act+(Nx-1)*stepX-0.93,ybeg_pwell-act_offset+2-1.2))
         	dbCreateRect(self,metal2_layer_drawing, Box(xbeg_act+0.96,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.61, xend_act+(Nx-1)*stepX-0.93,yend_pwell+act_offset+(Ny-1)*stepY+3.0))
         	#*************************************Metal3 Contact***************************************************************************************************
         	dbCreateRect(self,metal3_layer_drawing, Box(xbeg_act+0.96,ybeg_pwell-act_offset+met1_thick-3.5, xend_act+(Nx-1)*stepX-0.93,ybeg_pwell-act_offset+2-1.2))
         	dbCreateRect(self,metal3_layer_drawing, Box(xbeg_act+0.96,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.61, xend_act+(Nx-1)*stepX-0.93,yend_pwell+act_offset+(Ny-1)*stepY+3.0))
         	#***************************************************Metal4 Contact************************************************************************************
         	dbCreateRect(self,metal4_layer_drawing, Box(xbeg_act-3.19,ybeg_pwell-act_offset+2.1, xbeg_act-0.19,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-1.71))
         	#***************************************************Metal5 Contact**************************************************************************************
         	dbCreateRect(self, metal5_layer_drawing, Box(xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-6.5, yMet1-0.31, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+3.5, yMet2+(Ny-1)*stepY-SDcont_offset+0.54))
         	for yindex in range(int(math.floor(Ny))):
         		for xindex in range(int(math.floor(Nx))):
         			#******************************Metal1************************************************************************
         			dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.4, ybeg_pwell-act_offset+0.21+1.2, xcont_end+cont_metal1_over+xindex*stepX-0.2, yend_pwell+act_offset+(Ny-1)*stepY-0.21-1.2))
         			dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.13, ybeg_pwell-act_offset+0.21+1.2, xcont_end+cont_metal1_over+source_offset+xindex*stepX+0.07, yend_pwell+act_offset+(Ny-1)*stepY-0.21-1.2))
         			if RF==1:
         				dbCreateRect(self,metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,yend_pwell+act_offset+(Ny-1)*stepY+0.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52,yend_pwell+act_offset+(Ny-1)*stepY+0.85))
         				dbCreateRect(self,metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,ybeg_pwell-act_offset+met1_thick-1.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52,ybeg_pwell-act_offset+met1_thick-0.45))
         			
         			#*******************************Metal2****************************************************************************
         			dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.4, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+xindex*stepX-0.2, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.13, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+source_offset+xindex*stepX+0.07, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			if RF==1:
         				dbCreateRect(self,metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,yend_pwell+act_offset+(Ny-1)*stepY+0.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52,yend_pwell+act_offset+(Ny-1)*stepY+0.85))
         				dbCreateRect(self,metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,ybeg_pwell-act_offset+met1_thick-1.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52,ybeg_pwell-act_offset+met1_thick-0.45))
         				contactArray(self, 0, via1_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4,yend_pwell+act_offset+(Ny-1)*stepY+0.13, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57,yend_pwell+act_offset+(Ny-1)*stepY+0.87, 0.0, cont_Activ_overRec, 0.19, 0.22)
         				contactArray(self, 0, via1_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4,ybeg_pwell-act_offset+met1_thick-1.17, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57,ybeg_pwell-act_offset+met1_thick-0.43, 0.0, cont_Activ_overRec, 0.19, 0.22)
         			#*****************************************Metal3*******************************************************************
         			dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.4, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+xindex*stepX-0.2, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.13, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+source_offset+xindex*stepX+0.07, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			if RF==1:
         				dbCreateRect(self,metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,yend_pwell+act_offset+(Ny-1)*stepY+0.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52,yend_pwell+act_offset+(Ny-1)*stepY+0.85))
         				dbCreateRect(self,metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45,ybeg_pwell-act_offset+met1_thick-1.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52,ybeg_pwell-act_offset+met1_thick-0.45))
         				contactArray(self, 0, via2_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4,yend_pwell+act_offset+(Ny-1)*stepY+0.13, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57,yend_pwell+act_offset+(Ny-1)*stepY+0.87, 0.0, cont_Activ_overRec, 0.19, 0.22)
         				contactArray(self, 0, via2_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4,ybeg_pwell-act_offset+met1_thick-1.17, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57,ybeg_pwell-act_offset+met1_thick-0.43, 0.0, cont_Activ_overRec, 0.19, 0.22)
         			#*****************************Metal4*****************************************************************************************************
         			dbCreateRect(self, metal4_layer_drawing, Box(xbeg_act-0.9, ybeg_poly-ymet2_offset+yindex*stepY+0.07, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-0.025, ybeg_temp+ymet2_offset+yindex*stepY+0.14))
         			dbCreateRect(self, metal4_layer_drawing, Box(xbeg_act-0.9, yend_poly+ymet2_offset+(Ny-1)*stepY-0.17, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-0.025, yend_temp-ymet2_offset+(Ny-1)*stepY-0.02))
         			#********************************Metal5***************************************************************************************************
         			dbCreateRect(self, metal5_layer_drawing, Box(xbeg_act+4.1, yMet1+yindex*stepY-0.21, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+3.0, yMet2+yindex*stepY-SDcont_offset+0.44))
         			
         			
         	
